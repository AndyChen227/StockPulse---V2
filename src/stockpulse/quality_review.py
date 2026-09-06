"""Offline review preparation and descriptive anomaly replay; no external calls."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from typing import Any, Sequence

from stockpulse.anomaly import AnomalyConfig, replay_anomalies


def calibration_report(payload: dict[str, Any]) -> dict[str, Any]:
    metrics = payload.get("metrics", [])
    if not metrics:
        raise ValueError("Export must contain non-empty metrics.")
    dates = [str(row["stat_date"]) for row in metrics]
    if len(dates) != len(set(dates)):
        raise ValueError("Export must contain one metric per date and analysis version.")
    candidates = []
    for threshold in (0.35, 0.5, 0.65):
        results = replay_anomalies(
            metrics, topic_metrics=payload.get("topic_metrics", []),
            topic_version=payload.get("topic_version"),
            config=AnomalyConfig(sentiment_shift_threshold=threshold),
        )
        states = Counter(result.status for result in results)
        eligible = states["normal"] + states["anomaly"]
        candidates.append({
            "detector_version": results[-1].detector_version,
            "status_counts": dict(states), "eligible_days": eligible,
            "alert_rate": states["anomaly"] / eligible if eligible else None,
            "evaluations": [asdict(result) for result in results],
        })
    return {"schema_version": 1, "input_sha256": sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest(),
            "candidates": candidates,
            "limitations": ["Daily aggregate replay cannot reconstruct historical morning sessions.",
                            "No human event labels supplied: precision, recall and an optimal threshold are not established.",
                            "No production settings or stored evaluations were changed."]}


def review_rows(payload: Any) -> list[dict[str, Any]]:
    messages = payload.get("data", []) if isinstance(payload, dict) else payload
    if not isinstance(messages, list) or not messages:
        raise ValueError("Message export must be a non-empty list or API data envelope.")
    rows = []
    seen = set()
    for message in messages:
        identity = str(message["message_id"])
        if identity in seen:
            continue
        seen.add(identity)
        rows.append({"id": identity, "text": message["body"], "created_at": message["created_at"],
                     "label": None, "topics": None, "ambiguous": None,
                     "reviewer": None, "second_reviewer": None, "rationale": "",
                     "status": "pending", "split": "development"})
    return rows


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("replay", "prepare-review"))
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.input.resolve() == args.output.resolve():
        raise ValueError("Output must not overwrite the input export.")
    if args.output.exists():
        raise ValueError("Choose a new output path; existing review artifacts are preserved.")
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    result = calibration_report(payload) if args.mode == "replay" else review_rows(payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

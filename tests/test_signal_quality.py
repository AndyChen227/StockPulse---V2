"""Regression cases for signal correctness and safe offline review."""

from dataclasses import replace
from datetime import datetime
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from stockpulse.anomaly import evaluate_anomaly
from stockpulse.quality_review import calibration_report, review_rows, main as review_main
from stockpulse.sample_context import collection_freshness
from stockpulse.storage import get_anomaly_history, store_anomaly_results
from stockpulse.topics import extract_topics, RepresentativeMessage, select_representative_messages
from stockpulse.evaluation import main as evaluate_main
from stockpulse.sentiment import normalize_prediction


def metric(day, count=10, score=0, revision="1"):
    return {"stat_date": f"2026-08-{day:02d}", "analysis_version": "test-quality",
            "analyzed_count": count, "sentiment_score": score, "updated_at": revision}


class SignalQualityTests(unittest.TestCase):
    def test_three_topic_messages_cannot_bypass_sample_gate(self):
        rows = [metric(day) for day in range(1, 8)] + [metric(8, 3)]
        topic = [{"stat_date": "2026-08-08", "topic": "Robotaxi", "message_count": 3}]
        result = evaluate_anomaly(rows, topic_metrics=topic)
        self.assertEqual(result.status, "insufficient_sample")
        self.assertEqual(result.signals, ())

    def test_limited_history_does_not_become_a_volume_alert(self):
        rows = [metric(day, 5) for day in range(1, 8)] + [metric(8)]
        result = evaluate_anomaly(rows)
        self.assertEqual(result.status, "insufficient_history")
        self.assertEqual(result.signals, ())
        self.assertEqual(result.history_days, 0)

    def test_same_band_can_compare_but_count_is_not_a_signal(self):
        rows = [metric(day) for day in range(1, 8)] + [metric(8, 20)]
        self.assertEqual(evaluate_anomaly(rows).status, "normal")

    def test_same_day_changes_recovery_and_replay_preserve_snapshots(self):
        history = [metric(day) for day in range(1, 8)]
        results = [evaluate_anomaly(history + [metric(8, score=score, revision=str(i))])
                   for i, score in enumerate([0, .6, 0])]
        with TemporaryDirectory() as directory:
            db = Path(directory) / "quality.db"
            for i, result in enumerate(results):
                self.assertEqual(store_anomaly_results([result], database_path=db,
                    created_at=datetime.fromisoformat(f"2026-08-08T{10+i}:00:00+00:00")), 1)
            self.assertEqual(store_anomaly_results(results, database_path=db), 0)
            rows = get_anomaly_history(database_path=db)
            self.assertEqual([row["status"] for row in rows], ["normal", "anomaly", "normal"])
            self.assertEqual(rows[0]["fingerprint"], results[-1].fingerprint)
            self.assertEqual(get_anomaly_history(database_path=db, end_date="2026-08-07"), [])

    def test_future_topics_do_not_change_past_identity(self):
        metrics = [metric(day) for day in range(1, 9)]
        future = [{"stat_date": "2026-08-09", "topic": "Robotaxi", "message_count": 20}]
        self.assertEqual(evaluate_anomaly(metrics).fingerprint,
                         evaluate_anomaly(metrics, topic_metrics=future).fingerprint)

    def test_missing_topic_backfill_does_not_create_an_emerging_topic(self):
        metrics = [metric(day) for day in range(1, 9)]
        topics = [{"stat_date": "2026-08-08", "topic": "Robotaxi", "message_count": 10}]
        self.assertNotIn("topic_shift", evaluate_anomaly(metrics, topic_metrics=topics).signals)

    def test_unchanged_signal_with_new_input_revision_does_not_repeat_email(self):
        from stockpulse.pipeline import _anomaly_notification_key
        history = [metric(day) for day in range(1, 8)]
        first = evaluate_anomaly(history + [metric(8, score=.6, revision="first")])
        second = evaluate_anomaly(history + [metric(8, score=.6, revision="second")])
        self.assertNotEqual(first.fingerprint, second.fingerprint)
        self.assertEqual(_anomaly_notification_key(first), _anomaly_notification_key(second))

    def test_plural_forms_and_word_boundaries(self):
        for text, topic in [("Tesla margins improved", "Earnings & Margins"),
                            ("Tesla competitors cut prices", "Competition"),
                            ("Tesla factories expanded", "Manufacturing & Supply"),
                            ("Tesla discounts increased", "Deliveries & Demand")]:
            self.assertEqual(extract_topics(text)[0].topic, topic)
        self.assertEqual(extract_topics("The boardwalk has marginal value")[0].topic, "Other")

    def test_representatives_avoid_same_author_and_duplicate_body(self):
        base = RepresentativeMessage(1, "Robotaxi launch", "Robotaxi", 1, "Bullish", .9,
                                     10, "2026-08-08T10:00:00Z", None, "alice")
        candidates = [base, replace(base, message_id=2, body="Different story"),
                      replace(base, message_id=3, username="bob", body="robotaxi LAUNCH!"),
                      replace(base, message_id=4, username="carol", body="Distinct report")]
        selected = select_representative_messages(candidates)
        self.assertEqual(len({m.username for m in selected}), len(selected))
        self.assertLess(len(selected), len(candidates))

    def test_freshness_weekend_dst_and_grace(self):
        friday = {"started_at": "2026-03-06T23:00:00Z", "finished_at": "2026-03-06T23:02:00Z"}
        sunday = collection_freshness(friday, now=datetime.fromisoformat("2026-03-08T12:00:00-04:00"))
        self.assertEqual(sunday["status"], "current")
        self.assertEqual(sunday["next_collection_at"], "2026-03-09T09:15:00-04:00")
        self.assertEqual(collection_freshness(friday, now=datetime.fromisoformat("2026-03-09T09:30:00-04:00"))["status"], "current")
        self.assertEqual(collection_freshness(friday, now=datetime.fromisoformat("2026-03-09T09:46:00-04:00"))["status"], "overdue")

    def test_review_template_does_not_pretend_labels_are_reviewed(self):
        rows = review_rows([{"message_id": 1, "body": "TSLA", "created_at": "2026-08-01"}])
        self.assertIsNone(rows[0]["label"])
        self.assertEqual(rows[0]["status"], "pending")

    def test_replay_reports_rates_without_selecting_a_winner(self):
        report = calibration_report({"metrics": [metric(day) for day in range(1, 9)]})
        self.assertEqual(len(report["candidates"]), 3)
        self.assertEqual(report["candidates"][0]["alert_rate"], 0)
        self.assertNotIn("recommended_threshold", report)

    def test_review_cli_preserves_existing_output(self):
        with TemporaryDirectory() as directory:
            p = Path(directory)
            (p / "input.json").write_text("{}")
            (p / "output.json").write_text("do not overwrite")
            with self.assertRaises(ValueError):
                review_main(["replay", "--input", str(p / "input.json"), "--output", str(p / "output.json")])
            self.assertEqual((p / "output.json").read_text(), "do not overwrite")

    def test_default_evaluation_does_not_send_held_out_text_to_model(self):
        with TemporaryDirectory() as directory:
            p = Path(directory) / "dataset.jsonl"
            p.write_text("\n".join(json.dumps({"id": str(i), "text": text, "label": "Neutral",
                          "topic": "test", "split": split}) for i, (text, split) in enumerate([
                          ("development text", "development"), ("DO NOT EVALUATE", "held_out")])))
            with patch("stockpulse.evaluation.SentimentAnalyzer") as analyzer, patch("builtins.print"):
                analyzer.return_value.analyze.return_value = [normalize_prediction({"label": "neutral", "score": .9})]
                evaluate_main(["--dataset", str(p)])
                analyzer.return_value.analyze.assert_called_once_with(["development text"])


if __name__ == "__main__":
    unittest.main()

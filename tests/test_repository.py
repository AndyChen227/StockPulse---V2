"""Backend-neutral repository contract tests, currently exercised by SQLite."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_PATH))

from stockpulse.repository import SQLiteRepository, StockPulseRepository  # noqa: E402
from stockpulse.anomaly import evaluate_anomaly  # noqa: E402
from stockpulse.storage import MessageAnalysis, MessageTopic, RunResult  # noqa: E402
from stockpulse.topics import (  # noqa: E402
    TOPIC_ANALYSIS_VERSION,
    extract_topics,
    select_representative_messages,
)


VALID_MESSAGE = {
    "messageId": 101,
    "body": "$TSLA repository contract",
    "createdAt": "2026-08-05T23:30:00-07:00",
    "sentiment": "Bullish",
    "symbols": ["TSLA"],
    "username": "tester",
    "userFollowers": 10,
    "url": "https://example.com/101",
}


class RepositoryContractMixin:
    """Tests that every future storage backend must pass unchanged."""

    repository: StockPulseRepository

    def test_same_day_anomaly_snapshots_and_date_filters(self) -> None:
        history = [{"stat_date": f"2026-08-{day:02d}", "analysis_version": "snapshot-test",
                    "analyzed_count": 10, "sentiment_score": 0} for day in range(1, 8)]
        snapshots = []
        for revision, score in enumerate((0, .6, 0)):
            result = evaluate_anomaly(history + [{"stat_date": "2026-08-08", "analysis_version": "snapshot-test",
                                     "analyzed_count": 10, "sentiment_score": score, "updated_at": str(revision)}])
            snapshots.append(result)
            self.assertEqual(self.repository.store_anomaly_results([result]), 1)
        self.assertEqual(self.repository.store_anomaly_results(snapshots), 0)
        rows = self.repository.get_anomaly_history(analysis_version="snapshot-test", start_date="2026-08-08", end_date="2026-08-08")
        self.assertEqual([r["status"] for r in rows], ["normal", "anomaly", "normal"])
        self.assertEqual(rows[0]["fingerprint"], snapshots[-1].fingerprint)
        self.assertEqual(self.repository.get_anomaly_history(analysis_version="snapshot-test", end_date="2026-08-07"), [])

    def test_message_write_is_idempotent_and_updates_daily_stats(self) -> None:
        first = self.repository.store_messages([VALID_MESSAGE])
        second = self.repository.store_messages([VALID_MESSAGE])
        stats = self.repository.get_daily_stats()

        self.assertEqual((first.inserted, first.duplicates), (1, 0))
        self.assertEqual((second.inserted, second.duplicates), (0, 1))
        self.assertEqual(stats[0]["stat_date"], "2026-08-06")
        self.assertEqual(stats[0]["total_messages"], 1)

    def test_message_explorer_filters_topics_and_uses_stable_cursor(self) -> None:
        messages = [
            {
                **VALID_MESSAGE,
                "messageId": 201,
                "body": "Older robotaxi discussion",
                "createdAt": "2026-08-01T00:00:00Z",
                "url": "https://example.com/201",
            },
            {
                **VALID_MESSAGE,
                "messageId": 202,
                "body": "Delivery update",
                "createdAt": "2026-08-02T00:00:00Z",
                "url": "https://example.com/202",
            },
            {
                **VALID_MESSAGE,
                "messageId": 203,
                "body": "Robotaxi is 100% ready",
                "createdAt": "2026-08-03T00:00:00Z",
                "url": "https://example.com/203",
            },
        ]
        self.repository.store_messages(messages)
        self.repository.store_message_topics(
            [
                MessageTopic(
                    message_id=203,
                    topic="Robotaxi",
                    score=1.0,
                    matched_terms=("robotaxi",),
                    rank=1,
                    topic_version=TOPIC_ANALYSIS_VERSION,
                )
            ]
        )

        first_page = self.repository.get_messages(
            limit=2, topic_version=TOPIC_ANALYSIS_VERSION
        )
        second_page = self.repository.get_messages(
            limit=2,
            before_created_at=first_page[-1]["created_at"],
            before_message_id=first_page[-1]["message_id"],
            topic_version=TOPIC_ANALYSIS_VERSION,
        )
        literal_wildcard = self.repository.get_messages(
            query="%", topic_version=TOPIC_ANALYSIS_VERSION
        )
        topic_filtered = self.repository.get_messages(
            topic="Robotaxi", topic_version=TOPIC_ANALYSIS_VERSION
        )

        self.assertEqual([row["message_id"] for row in first_page], [203, 202])
        self.assertEqual([row["message_id"] for row in second_page], [201])
        self.assertEqual([row["message_id"] for row in literal_wildcard], [203])
        self.assertEqual([row["message_id"] for row in topic_filtered], [203])
        self.assertEqual(topic_filtered[0]["topics"][0]["topic"], "Robotaxi")
        self.assertNotIn("raw_json", topic_filtered[0])

    def test_run_lifecycle_preserves_operational_metadata(self) -> None:
        run_id = self.repository.start_run(
            "collect",
            symbol="TSLA",
            max_messages=5,
            max_total_charge_usd="0.05",
        )
        self.repository.finish_run(
            run_id,
            RunResult(
                status="succeeded",
                message_count=1,
                inserted_count=1,
                external_run_id="apify-run-1",
                external_dataset_id="dataset-1",
            ),
        )
        run = self.repository.get_run_history()[0]
        detail = self.repository.get_run(run_id)
        filtered = self.repository.get_run_history(
            status="succeeded",
            action="collect",
            start_date=run["started_at"][:10],
            end_date=run["started_at"][:10],
        )

        self.assertEqual(run["run_id"], run_id)
        self.assertEqual(run["status"], "succeeded")
        self.assertEqual(run["max_total_charge_usd"], "0.05")
        self.assertEqual(run["external_run_id"], "apify-run-1")
        self.assertEqual(run["external_dataset_id"], "dataset-1")
        self.assertEqual(detail, run)
        self.assertEqual([item["run_id"] for item in filtered], [run_id])
        self.assertEqual(
            self.repository.get_run_history(status="failed"),
            [],
        )

    def test_database_readiness_accepts_a_supported_schema(self) -> None:
        self.repository.store_messages([VALID_MESSAGE])

        self.assertTrue(self.repository.check_ready())

    def test_topic_lifecycle_is_versioned_idempotent_and_source_linked(self) -> None:
        self.repository.store_messages([VALID_MESSAGE])
        analysis_version = "test-analysis-v1"
        self.repository.store_message_analyses(
            [
                MessageAnalysis(
                    message_id=101,
                    sentiment="Bullish",
                    confidence=0.9,
                    model_name="test-model",
                    model_revision="test-revision",
                    raw_label="positive",
                    low_confidence=False,
                    confidence_threshold=0.6,
                    analysis_version=analysis_version,
                )
            ]
        )
        candidates = self.repository.get_topic_candidates(
            topic_version=TOPIC_ANALYSIS_VERSION,
            analysis_version=analysis_version,
            limit=10,
        )
        predictions = extract_topics("Delivery demand and inventory are improving.")
        assignments = [
            MessageTopic(
                message_id=101,
                topic=prediction.topic,
                score=prediction.score,
                matched_terms=prediction.matched_terms,
                rank=prediction.rank,
                topic_version=prediction.topic_version,
            )
            for prediction in predictions
        ]
        first = self.repository.store_message_topics(assignments)
        second = self.repository.store_message_topics(assignments)
        pending_after = self.repository.get_topic_candidates(
            topic_version=TOPIC_ANALYSIS_VERSION,
            analysis_version=analysis_version,
            limit=10,
        )
        summary = self.repository.get_topic_summary(
            topic_version=TOPIC_ANALYSIS_VERSION
        )
        history = self.repository.get_topic_daily_stats(
            topic_version=TOPIC_ANALYSIS_VERSION
        )
        excluded_history = self.repository.get_topic_daily_stats(
            topic_version=TOPIC_ANALYSIS_VERSION,
            start_date="2026-08-07",
        )
        representative_candidates = self.repository.get_representative_candidates(
            topic="Deliveries & Demand",
            topic_version=TOPIC_ANALYSIS_VERSION,
        )
        representatives = select_representative_messages(representative_candidates)

        self.assertEqual([candidate.message_id for candidate in candidates], [101])
        self.assertEqual(first, 1)
        self.assertEqual(second, 0)
        self.assertEqual(pending_after, [])
        self.assertEqual(summary[0]["topic"], "Deliveries & Demand")
        self.assertEqual(summary[0]["message_count"], 1)
        self.assertEqual(history[0]["stat_date"], "2026-08-06")
        self.assertEqual(history[0]["topic"], "Deliveries & Demand")
        self.assertEqual(history[0]["bullish_count"], 1)
        self.assertEqual(history[0]["sentiment_score"], 1.0)
        self.assertEqual(excluded_history, [])
        with self.assertRaisesRegex(ValueError, "cannot be after"):
            self.repository.get_topic_daily_stats(
                topic_version=TOPIC_ANALYSIS_VERSION,
                start_date="2026-08-07",
                end_date="2026-08-06",
            )
        self.assertEqual(representatives[0].message_id, 101)
        self.assertEqual(representatives[0].url, "https://example.com/101")

    def test_anomaly_results_are_versioned_idempotent_and_queryable(self) -> None:
        metrics = [
            {
                "stat_date": f"2026-08-{day:02d}",
                "analysis_version": "analysis-v1",
                "analyzed_count": 10,
                "sentiment_score": 0.0,
            }
            for day in range(1, 8)
        ]
        metrics.append(
            {
                "stat_date": "2026-08-08",
                "analysis_version": "analysis-v1",
                "analyzed_count": 25,
                "sentiment_score": -0.5,
            }
        )
        result = evaluate_anomaly(metrics)

        first = self.repository.store_anomaly_results([result])
        second = self.repository.store_anomaly_results([result])
        history = self.repository.get_anomaly_history(
            analysis_version="analysis-v1",
            detector_version=result.detector_version,
            anomalies_only=True,
        )

        self.assertEqual(first, 1)
        self.assertEqual(second, 0)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["fingerprint"], result.fingerprint)
        self.assertEqual(history[0]["signals"], result.signals)


class SQLiteRepositoryContractTests(RepositoryContractMixin, unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        database_path = Path(self.temporary_directory.name) / "stockpulse.db"
        self.repository = SQLiteRepository(database_path)


if __name__ == "__main__":
    unittest.main()

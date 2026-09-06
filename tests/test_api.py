"""HTTP contract tests for the read-only dashboard API."""

from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock, patch


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from fastapi.testclient import TestClient  # noqa: E402

from stockpulse.api import create_app  # noqa: E402


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = MagicMock()
        self.repository.get_ai_daily_stats.return_value = [
            {
                "stat_date": "2026-08-05",
                "analyzed_count": 10,
                "sentiment_score": 0.2,
            },
            {
                "stat_date": "2026-08-06",
                "analyzed_count": 12,
                "sentiment_score": -0.1,
            },
        ]
        self.repository.get_anomaly_history.return_value = []
        self.repository.get_run_history.return_value = []
        self.repository.get_topic_summary.return_value = []
        self.repository.get_topic_daily_stats.return_value = []
        self.repository.get_messages.return_value = []
        self.repository.get_run.return_value = None
        self.repository.check_ready.return_value = True
        self.client = TestClient(
            create_app(
                repository=self.repository,
                analysis_version="analysis-test-v1",
            )
        )

    def test_topic_range_is_weighted_and_forwarded(self) -> None:
        self.repository.get_topic_daily_stats.return_value = [
            {"topic": "Robotaxi", "message_count": 2, "average_topic_score": .5},
            {"topic": "Robotaxi", "message_count": 1, "average_topic_score": 1},
        ]
        response = self.client.get("/api/v1/topics?start_date=2026-08-01&end_date=2026-08-07")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"][0]["message_count"], 3)
        self.assertAlmostEqual(response.json()["data"][0]["average_score"], .6667)
        self.assertEqual(self.repository.get_topic_daily_stats.call_args.kwargs["start_date"], "2026-08-01")

    def test_anomaly_range_validation_and_evidence(self) -> None:
        from dataclasses import asdict
        from stockpulse.anomaly import evaluate_anomaly
        result = evaluate_anomaly([{"stat_date": "2026-08-08", "analysis_version": "v1", "analyzed_count": 3, "sentiment_score": 0}])
        self.repository.get_anomaly_history.return_value = [asdict(result)]
        response = self.client.get("/api/v1/anomalies?start_date=2026-08-08&end_date=2026-08-08")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"][0]["sample_adequacy"]["key"], "insufficient")
        self.assertEqual(self.repository.get_anomaly_history.call_args.kwargs["start_date"], "2026-08-08")
        self.assertEqual(self.client.get("/api/v1/anomalies?start_date=2026-08-09&end_date=2026-08-08").status_code, 422)

    def test_health_has_stable_versioned_contract(self) -> None:
        response = self.client.get("/api/v1/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
        self.assertEqual(response.json()["api_version"], "v1")

    def test_dashboard_shell_is_served_at_the_root(self) -> None:
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        self.assertIn("StockPulse", response.text)
        self.assertIn("Run collection", response.text)
        self.assertIn("disabled", response.text)

    def test_dashboard_assets_are_served_locally(self) -> None:
        stylesheet = self.client.get("/assets/styles.css")
        script = self.client.get("/assets/app.js")

        self.assertEqual(stylesheet.status_code, 200)
        self.assertIn("text/css", stylesheet.headers["content-type"])
        self.assertIn("--green", stylesheet.text)
        self.assertIn("[hidden] { display: none !important; }", stylesheet.text)
        self.assertEqual(script.status_code, 200)
        self.assertIn("javascript", script.headers["content-type"])
        self.assertIn("/api/v1/overview", script.text)

    def test_readiness_checks_database_separately_from_liveness(self) -> None:
        ready = self.client.get("/api/v1/ready")
        self.repository.check_ready.return_value = False
        unavailable = self.client.get("/api/v1/ready")

        self.assertEqual(ready.status_code, 200)
        self.assertEqual(ready.json()["status"], "ready")
        self.assertEqual(unavailable.status_code, 503)
        self.assertEqual(unavailable.json()["error"]["code"], "request_error")

    def test_overview_combines_latest_dashboard_data(self) -> None:
        self.repository.get_topic_summary.return_value = [
            {"topic": "Robotaxi", "message_count": 4, "average_score": 0.9}
        ]

        response = self.client.get("/api/v1/overview")

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["symbol"], "TSLA")
        self.assertEqual(body["latest_metric"]["stat_date"], "2026-08-06")
        self.assertEqual(body["latest_metric"]["sample_adequacy"]["key"], "full_daily_bounded")
        self.assertEqual(body["top_topics"][0]["topic"], "Robotaxi")
        self.assertEqual(body["versions"]["analysis"], "analysis-test-v1")

    def test_sentiment_history_filters_inclusive_date_range(self) -> None:
        response = self.client.get(
            "/api/v1/metrics/sentiment",
            params={"start_date": "2026-08-06", "end_date": "2026-08-06"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["data"]), 1)
        self.assertEqual(response.json()["data"][0]["stat_date"], "2026-08-06")

    def test_invalid_date_range_returns_422(self) -> None:
        response = self.client.get(
            "/api/v1/topics/history",
            params={"start_date": "2026-08-07", "end_date": "2026-08-06"},
        )

        self.assertEqual(response.status_code, 422)
        self.repository.get_topic_daily_stats.assert_not_called()

    def test_anomaly_query_is_bounded_and_filtered(self) -> None:
        response = self.client.get(
            "/api/v1/anomalies", params={"anomalies_only": "true", "limit": 25}
        )

        self.assertEqual(response.status_code, 200)
        self.repository.get_anomaly_history.assert_called_with(
            analysis_version="analysis-test-v1",
            detector_version=response.json()["meta"]["detector_version"],
            anomalies_only=True,
            start_date=None,
            end_date=None,
            limit=25,
        )

    def test_limits_are_rejected_before_repository_access(self) -> None:
        response = self.client.get("/api/v1/runs", params={"limit": 101})

        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["error"]["code"], "validation_error")
        self.repository.get_run_history.assert_not_called()

    def test_run_history_filters_and_detail_not_found(self) -> None:
        history = self.client.get(
            "/api/v1/runs",
            params={
                "status": "failed",
                "action": "collect",
                "start_date": "2026-08-01",
                "end_date": "2026-08-05",
                "limit": 10,
            },
        )
        missing = self.client.get("/api/v1/runs/missing-run")

        self.assertEqual(history.status_code, 200)
        self.repository.get_run_history.assert_called_with(
            limit=10,
            status="failed",
            action="collect",
            start_date="2026-08-01",
            end_date="2026-08-05",
        )
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json()["error"]["code"], "not_found")
        self.assertEqual(missing.json()["error"]["message"], "Run not found")

    def test_run_history_derives_eastern_collection_session(self) -> None:
        self.repository.get_run_history.return_value = [{
            "run_id": "run-morning", "action": "pipeline", "status": "succeeded",
            "started_at": "2026-08-20T13:15:00+00:00",
        }]

        response = self.client.get("/api/v1/runs")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"][0]["collection_session"], "morning")

    def test_run_detail_returns_complete_record(self) -> None:
        self.repository.get_run.return_value = {
            "run_id": "run-1",
            "status": "failed",
            "error_type": "ExampleError",
            "error_message": "bounded error",
        }

        response = self.client.get("/api/v1/runs/run-1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["error_message"], "bounded error")

    def test_message_explorer_returns_stable_next_cursor(self) -> None:
        self.repository.get_messages.return_value = [
            {
                "message_id": message_id,
                "created_at": f"2026-08-0{message_id}T00:00:00+00:00",
                "body": f"message {message_id}",
                "topics": [],
            }
            for message_id in (3, 2, 1)
        ]

        first = self.client.get("/api/v1/messages", params={"limit": 2})

        self.assertEqual(first.status_code, 200)
        self.assertEqual([row["message_id"] for row in first.json()["data"]], [3, 2])
        self.assertTrue(first.json()["meta"]["has_more"])
        cursor = first.json()["meta"]["next_cursor"]
        self.repository.get_messages.return_value = []

        second = self.client.get(
            "/api/v1/messages", params={"limit": 2, "cursor": cursor}
        )

        self.assertEqual(second.status_code, 200)
        call = self.repository.get_messages.call_args
        self.assertEqual(call.kwargs["before_message_id"], 2)
        self.assertEqual(call.kwargs["before_created_at"], "2026-08-02T00:00:00+00:00")

    def test_message_filters_are_validated_before_query(self) -> None:
        invalid_cursor = self.client.get(
            "/api/v1/messages", params={"cursor": "not-a-cursor"}
        )
        invalid_confidence = self.client.get(
            "/api/v1/messages", params={"minimum_confidence": 1.5}
        )

        self.assertEqual(invalid_cursor.status_code, 422)
        self.assertEqual(invalid_confidence.status_code, 422)
        self.repository.get_messages.assert_not_called()

    def test_manual_actions_are_disabled_by_default(self) -> None:
        capabilities = self.client.get("/api/v1/actions/capabilities")
        response = self.client.post("/api/v1/actions/collect/confirmation")

        self.assertFalse(capabilities.json()["enabled"])
        self.assertEqual(response.status_code, 503)

    def test_collection_requires_authentication_confirmation_and_is_single_use(self) -> None:
        secret = "action-secret-with-at-least-32-characters"
        dispatcher = MagicMock(return_value="dispatch-1")
        self.repository.start_run.return_value = "run-1"
        with patch.dict(
            "os.environ", {"STOCKPULSE_ACTION_API_TOKEN": secret}, clear=True
        ):
            client = TestClient(
                create_app(
                    repository=self.repository,
                    analysis_version="analysis-test-v1",
                    action_dispatcher=dispatcher,
                )
            )
        unauthorized = client.post("/api/v1/actions/collect/confirmation")
        headers = {"Authorization": f"Bearer {secret}"}
        confirmation = client.post(
            "/api/v1/actions/collect/confirmation", headers=headers
        )
        token = confirmation.json()["confirmation"]
        accepted = client.post(
            "/api/v1/actions/collect",
            headers=headers,
            json={"confirmation": token},
        )
        replayed = client.post(
            "/api/v1/actions/collect",
            headers=headers,
            json={"confirmation": token},
        )

        self.assertEqual(unauthorized.status_code, 401)
        self.assertEqual(confirmation.status_code, 200)
        self.assertEqual(confirmation.json()["max_messages"], 5)
        self.assertEqual(confirmation.json()["max_total_charge_usd"], "0.05")
        self.assertEqual(accepted.status_code, 202)
        self.assertEqual(accepted.json()["run_id"], "run-1")
        self.assertEqual(replayed.status_code, 409)
        self.repository.start_run.assert_called_once()
        dispatcher.assert_called_once()


if __name__ == "__main__":
    unittest.main()

"""Static checks for the Cloud Run service container contract."""

from pathlib import Path
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class ContainerContractTests(unittest.TestCase):
    def test_service_image_uses_cloud_run_port_and_non_root_user(self) -> None:
        dockerfile = (PROJECT_ROOT / "deploy" / "containers" / "service.Dockerfile").read_text(
            encoding="utf-8"
        )

        self.assertIn("PORT=8080", dockerfile)
        self.assertIn('CMD ["stockpulse-api"]', dockerfile)
        self.assertIn('python -m pip install --no-cache-dir ".[postgres]"', dockerfile)
        self.assertIn("USER stockpulse", dockerfile)
        self.assertLess(
            dockerfile.index("USER stockpulse"),
            dockerfile.index('CMD ["stockpulse-api"]'),
        )
        self.assertIn("/api/v1/health", dockerfile)

    def test_container_context_excludes_secrets_and_local_data(self) -> None:
        ignored = {
            line.strip()
            for line in (PROJECT_ROOT / ".dockerignore")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.strip() and not line.startswith("#")
        }

        self.assertTrue({".env", ".env.*", "data", "*.db", "raw*.json"} <= ignored)

    def test_ci_verifies_postgres_runtime_inside_image(self) -> None:
        workflow = (PROJECT_ROOT / ".github" / "workflows" / "tests.yml").read_text(
            encoding="utf-8"
        )

        self.assertIn("import psycopg, psycopg_pool", workflow)

    def test_daily_job_image_has_ai_postgres_and_pinned_model(self) -> None:
        dockerfile = (PROJECT_ROOT / "deploy" / "containers" / "job.Dockerfile").read_text(
            encoding="utf-8"
        )
        workflow = (PROJECT_ROOT / ".github" / "workflows" / "tests.yml").read_text(
            encoding="utf-8"
        )

        self.assertIn('".[ai,postgres]"', dockerfile)
        self.assertIn("python -m stockpulse.model_cache", dockerfile)
        self.assertIn('CMD ["stockpulse", "--daily-pipeline"]', dockerfile)
        self.assertIn("local_files_only=True", workflow)


if __name__ == "__main__":
    unittest.main()

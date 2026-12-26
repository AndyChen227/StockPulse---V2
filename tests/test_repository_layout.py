"""Protect the human-readable repository layout and its tool references."""

from pathlib import Path
import re
import unittest
from urllib.parse import unquote


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _markdown_files() -> list[Path]:
    """Return project pages, ignoring virtual environments and build output."""

    skipped = {".git", ".venv", "venv", "build", "data", "node_modules"}
    return sorted(
        path
        for path in PROJECT_ROOT.rglob("*.md")
        if not skipped & set(path.relative_to(PROJECT_ROOT).parts)
    )


class RepositoryLayoutTests(unittest.TestCase):
    def test_github_cannot_override_the_product_readme(self) -> None:
        self.assertTrue((PROJECT_ROOT / "README.md").is_file())
        self.assertFalse((PROJECT_ROOT / ".github" / "README.md").exists())

    def test_runtime_setup_files_are_grouped(self) -> None:
        expected = (
            "config/env.example",
            "config/requirements/base.txt",
            "config/requirements/ai.txt",
            "config/requirements/postgres.txt",
            "deploy/containers/service.Dockerfile",
            "deploy/containers/job.Dockerfile",
        )
        for relative_path in expected:
            with self.subTest(path=relative_path):
                self.assertTrue((PROJECT_ROOT / relative_path).is_file())

        retired_root_files = (
            ".env.example",
            "requirements.txt",
            "requirements-ai.txt",
            "requirements-postgres.txt",
            "Dockerfile",
            "Dockerfile.job",
        )
        for filename in retired_root_files:
            with self.subTest(retired=filename):
                self.assertFalse((PROJECT_ROOT / filename).exists())

    def test_ci_uses_the_grouped_paths(self) -> None:
        workflow = (PROJECT_ROOT / ".github/workflows/tests.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("config/requirements/postgres.txt", workflow)
        self.assertIn("deploy/containers/service.Dockerfile", workflow)
        self.assertIn("deploy/containers/job.Dockerfile", workflow)

    def test_optional_requirement_sets_include_grouped_base(self) -> None:
        for filename in ("ai.txt", "postgres.txt"):
            requirements = (
                PROJECT_ROOT / "config" / "requirements" / filename
            ).read_text(encoding="utf-8")
            self.assertEqual(requirements.splitlines()[0], "-r base.txt")

    def test_documentation_is_grouped_by_reader_need(self) -> None:
        expected = (
            "docs/status.md",
            "docs/dashboard.md",
            "docs/glossary.md",
            "docs/analysis/sentiment-evaluation.md",
            "docs/analysis/topic-analysis.md",
            "docs/analysis/anomaly-detection.md",
            "docs/design/api.md",
            "docs/design/postgresql.md",
            "docs/design/cloud-run.md",
            "docs/design/why-postgresql.md",
            "docs/operations/google-cloud-runbook.md",
            "docs/operations/next-release.md",
            "docs/history/project-history.md",
            "docs/history/project-plan.md",
        )
        for relative_path in expected:
            with self.subTest(path=relative_path):
                self.assertTrue((PROJECT_ROOT / relative_path).is_file())

    def test_important_folders_explain_themselves(self) -> None:
        folders = (
            ".",
            "config",
            "deploy",
            "deploy/containers",
            "docs",
            "docs/analysis",
            "docs/design",
            "docs/history",
            "docs/operations",
            "evaluations",
            "src/stockpulse",
            "src/stockpulse/collector",
            "src/stockpulse/web",
            "tests",
        )
        for folder in folders:
            with self.subTest(folder=folder):
                self.assertTrue((PROJECT_ROOT / folder / "README.md").is_file())

    def test_relative_markdown_links_resolve(self) -> None:
        link_pattern = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
        failures: list[str] = []

        for markdown_file in _markdown_files():
            text = markdown_file.read_text(encoding="utf-8")
            for raw_target in link_pattern.findall(text):
                target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
                if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                    continue
                relative_target = unquote(target.split("#", 1)[0].split("?", 1)[0])
                resolved = (markdown_file.parent / relative_target).resolve()
                if not resolved.exists():
                    failures.append(
                        f"{markdown_file.relative_to(PROJECT_ROOT)} -> {target}"
                    )

        self.assertEqual(failures, [], "Broken Markdown links:\n" + "\n".join(failures))

    def test_every_page_has_both_languages_and_a_switch_button(self) -> None:
        """Keep page.md (English) and page.zh.md (Chinese) paired and in step."""

        def headings(text: str) -> int:
            without_code = re.sub(r"(?ms)^```.*?^```", "", text)
            return len(re.findall(r"(?m)^#{1,4} ", without_code))

        for markdown_file in _markdown_files():
            chinese = markdown_file.name.endswith(".zh.md")
            twin_name = (
                markdown_file.name.removesuffix(".zh.md") + ".md"
                if chinese
                else markdown_file.name.removesuffix(".md") + ".zh.md"
            )
            twin = markdown_file.with_name(twin_name)
            with self.subTest(path=markdown_file.relative_to(PROJECT_ROOT)):
                self.assertTrue(twin.is_file(), f"Missing {twin_name}")
                text = markdown_file.read_text(encoding="utf-8")
                button = "lang-zh.svg" if chinese else "lang-en.svg"
                self.assertIn(f'href="{twin_name}"', text)
                self.assertIn(button, text)
                self.assertRegex(text, r"[\u4e00-\u9fff]" if chinese else r"[A-Za-z]{3}")
                self.assertEqual(
                    headings(text),
                    headings(twin.read_text(encoding="utf-8")),
                    "English and Chinese pages must have matching structure",
                )

    def test_rollout_prerequisites_stay_documented(self) -> None:
        expected = {
            "docs/status.md": ("Fill in the past", "Replay the anomaly check"),
            "docs/status.zh.md": ("补历史数据", "重跑异常检测"),
        }
        for relative_path, markers in expected.items():
            text = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
            for marker in markers:
                with self.subTest(path=relative_path, marker=marker):
                    self.assertIn(marker, text)


if __name__ == "__main__":
    unittest.main()

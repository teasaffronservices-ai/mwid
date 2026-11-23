"""Check duplicate document markers without treating examples as headings."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest


spec = importlib.util.spec_from_file_location(
    "structure", Path(__file__).resolve().parents[1] / "check_structure.py"
)
structure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(structure)


class MarkdownDocumentTests(unittest.TestCase):
    def test_duplicate_atx_and_setext_headings_report_both_lines(self):
        content = "# First\n\nSecond\n======\n\n## Sources\n\n## Sources ##\n"
        self.assertEqual(
            structure.markdown_document_errors("guide.md", content),
            ["guide.md: multiple H1 headings on lines 1, 3",
             "guide.md: multiple Sources headings on lines 6, 8"],
        )

    def test_frontmatter_fences_comments_and_code_are_ignored(self):
        content = (
            "---\n# YAML comment\n---\n"
            "# Workflow\n\n~~~markdown\n# Fenced example\n## Sources\n~~~~\n\n"
            "<!--\n# Hidden\n## Sources\n-->\n\n"
            "    # Indented example\n\n## Sources\n"
        )
        self.assertEqual(structure.markdown_document_errors("guide.md", content), [])

    def test_only_tracked_markdown_is_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            tracked = root / "tracked file.md"
            tracked.write_text("# First\n# Second\n")
            (root / "untracked.md").write_text("# One\n# Two\n")
            subprocess.run(["git", "add", "--", tracked.name], cwd=root, check=True)
            self.assertEqual(
                structure.tracked_markdown_errors(root),
                ["tracked file.md: multiple H1 headings on lines 1, 2"],
            )

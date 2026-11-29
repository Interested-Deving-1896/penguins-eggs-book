import tempfile
import unittest
from pathlib import Path

from scripts.resolve_source_links import resolve_source_links


class ResolveSourceLinksTests(unittest.TestCase):
    def test_resolves_blob_and_tree_markers_using_requested_ref(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            topic = root / "chromiumos"
            topic.mkdir()
            readme = topic / "README.md"
            readme.write_text(
                "[file]({{REPO_BLOB}}/src/file.ts)\n"
                "[directory]({{REPO_TREE}}/src)\n",
                encoding="utf-8",
            )

            changed = resolve_source_links(
                root, "Interested-Deving-1896/penguins-eggs", "feature/docs-refresh"
            )

            self.assertEqual(changed, 1)
            content = readme.read_text(encoding="utf-8")
            self.assertIn(
                "https://github.com/Interested-Deving-1896/penguins-eggs/blob/feature/docs-refresh/src/file.ts",
                content,
            )
            self.assertIn(
                "https://github.com/Interested-Deving-1896/penguins-eggs/tree/feature/docs-refresh/src",
                content,
            )
            self.assertNotIn("{{REPO_", content)

    def test_ignores_readmes_without_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            topic = root / "plain"
            topic.mkdir()
            readme = topic / "README.md"
            readme.write_text("# Plain guide\n", encoding="utf-8")

            self.assertEqual(
                resolve_source_links(root, "Interested-Deving-1896/penguins-eggs", "all-features"),
                0,
            )
            self.assertEqual(readme.read_text(encoding="utf-8"), "# Plain guide\n")

    def test_rejects_invalid_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                resolve_source_links(Path(tmp), "../bad/repo", "main")

    def test_rejects_empty_ref(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                resolve_source_links(Path(tmp), "owner/repo", "")


if __name__ == "__main__":
    unittest.main()

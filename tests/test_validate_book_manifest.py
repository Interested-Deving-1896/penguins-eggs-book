import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_book_manifest import validate


class ManifestValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "config").mkdir()
        (self.root / "docs").mkdir()
        (self.root / "docs" / "chapter.md").write_text("# Chapter\n", encoding="utf-8")
        self.manifest_path = self.root / "config" / "book-generation.json"
        self.manifest_path.write_text(
            json.dumps({
                "schema_version": 1,
                "generation": "legacy",
                "book": {
                    "repository": "owner/book",
                    "canonical_source_root": ".",
                    "navigation_file": "SUMMARY.md"
                },
                "software_source": {
                    "repository": "owner/software",
                    "ref": "all-features",
                    "upstream_provenance": {
                        "repository": "upstream/software",
                        "ref": "master",
                        "direction": "read-only"
                    }
                },
                "build": {
                    "engine": "mdbook",
                    "source_directory": ".",
                    "output_directory": "book"
                },
                "publication": {
                    "enabled": False,
                    "site_url": None,
                    "base_path": None
                }
            }),
            encoding="utf-8"
        )
        (self.root / "SUMMARY.md").write_text(
            "# Contents\n\n- [Chapter](docs/chapter.md)\n",
            encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def read_manifest(self):
        return json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def write_manifest(self, data):
        self.manifest_path.write_text(json.dumps(data), encoding="utf-8")

    def test_valid_manifest_and_navigation(self):
        self.assertEqual(validate(self.root, self.manifest_path), [])

    def test_missing_navigation_target_is_reported(self):
        (self.root / "SUMMARY.md").write_text(
            "- [Missing](docs/missing.md)\n", encoding="utf-8"
        )
        errors = validate(self.root, self.manifest_path)
        self.assertTrue(any("missing navigation target" in error for error in errors))

    def test_upstream_must_be_read_only(self):
        data = self.read_manifest()
        data["software_source"]["upstream_provenance"]["direction"] = "writable"
        self.write_manifest(data)
        errors = validate(self.root, self.manifest_path)
        self.assertTrue(any("read-only" in error for error in errors))

    def test_navigation_resolves_from_canonical_source_root(self):
        docs_root = self.root / "docs"
        (docs_root / "SUMMARY.md").write_text(
            "- [Chapter](chapter.md)\n", encoding="utf-8"
        )
        data = self.read_manifest()
        data["book"]["canonical_source_root"] = "docs"
        data["book"]["navigation_file"] = "SUMMARY.md"
        self.write_manifest(data)
        self.assertEqual(validate(self.root, self.manifest_path), [])

    def test_canonical_source_root_cannot_escape_repository(self):
        data = self.read_manifest()
        data["book"]["canonical_source_root"] = "../outside"
        self.write_manifest(data)
        errors = validate(self.root, self.manifest_path)
        self.assertTrue(any("canonical_source_root must remain inside" in error for error in errors))

    def test_navigation_must_be_inside_build_source_directory(self):
        (self.root / "docs" / "SUMMARY.md").write_text(
            "- [Chapter](chapter.md)\n", encoding="utf-8"
        )
        data = self.read_manifest()
        data["book"]["navigation_file"] = "SUMMARY.md"
        data["build"]["source_directory"] = "docs"
        self.write_manifest(data)
        errors = validate(self.root, self.manifest_path)
        self.assertTrue(any("navigation_file must be inside build.source_directory" in error for error in errors))

    def test_build_output_directory_cannot_escape_repository(self):
        data = self.read_manifest()
        data["build"]["output_directory"] = "../../outside"
        self.write_manifest(data)
        errors = validate(self.root, self.manifest_path)
        self.assertTrue(any("build.output_directory must remain inside" in error for error in errors))

    def test_build_output_directory_cannot_replace_source_directory(self):
        data = self.read_manifest()
        data["build"]["output_directory"] = "."
        self.write_manifest(data)
        errors = validate(self.root, self.manifest_path)
        self.assertTrue(any("must not equal build.source_directory" in error for error in errors))

    def test_build_source_directory_cannot_escape_repository(self):
        data = self.read_manifest()
        data["build"]["source_directory"] = "../../outside"
        self.write_manifest(data)
        errors = validate(self.root, self.manifest_path)
        self.assertTrue(any("build.source_directory must remain inside" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

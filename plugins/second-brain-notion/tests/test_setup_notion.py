import json
import tempfile
from pathlib import Path
import unittest

from scripts.config_paths import write_config
from scripts.setup_notion import (
    build_config,
    extract_notion_page_id,
    load_schema_statements,
    prepare_setup,
)


class SetupNotionTests(unittest.TestCase):
    def test_extract_notion_page_id_from_plain_and_slug_urls(self):
        compact = "3970fbe7e6c58009b31ce62f16f3e064"
        self.assertEqual(extract_notion_page_id(compact), compact)
        self.assertEqual(
            extract_notion_page_id(f"https://app.notion.com/p/second-brain-{compact}?source=copy_link"),
            compact,
        )
        self.assertEqual(
            extract_notion_page_id("3970fbe7-e6c5-8009-b31c-e62f16f3e064"),
            compact,
        )

    def test_prepare_setup_returns_database_schemas_and_config_path(self):
        root_page = "https://app.notion.com/p/3970fbe7e6c58009b31ce62f16f3e064"
        result = prepare_setup(root_page, config_path="~/tmp-second-brain/config.json")

        self.assertEqual(result["status"], "prepared")
        self.assertEqual(result["root_page_id"], "3970fbe7e6c58009b31ce62f16f3e064")
        self.assertIn("CREATE TABLE \"Codex Memory\"", result["schemas"]["memory"])
        self.assertIn("CREATE TABLE \"Codex Project Index\"", result["schemas"]["project_index"])
        self.assertIn("RELATION", result["relation_statement_template"])

    def test_load_schema_statements_finds_required_tables(self):
        statements = load_schema_statements()

        self.assertIn("Codex Memory", statements)
        self.assertIn("Codex Project Index", statements)

    def test_build_and_write_external_config(self):
        config = build_config(
            root_page_url="https://app.notion.com/p/3970fbe7e6c58009b31ce62f16f3e064",
            memory_database_id="memory-db",
            memory_data_source_url="collection://memory-ds",
            project_database_id="project-db",
            project_data_source_url="collection://project-ds",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "config.json"
            written = write_config(config, path=path)
            loaded = json.loads(written.read_text(encoding="utf-8"))

        self.assertEqual(loaded["memory_data_source_url"], "collection://memory-ds")
        self.assertEqual(loaded["project_data_source_url"], "collection://project-ds")


if __name__ == "__main__":
    unittest.main()

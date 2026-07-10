import unittest

from scripts.project_index import prepare_project


class ProjectIndexTests(unittest.TestCase):
    def test_prepare_project_outputs_notion_payload(self):
        result = prepare_project(
            {
                "project_name": "second brain",
                "repo": "mcp-notion-second-brain",
                "default_tags": ["second-brain", "notion", "mcp"],
                "important_commands": [
                    "PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s plugins/second-brain-notion/tests -t plugins/second-brain-notion",
                    "python3 /path/to/validate_plugin.py plugins/second-brain-notion",
                ],
            }
        )
        self.assertEqual(result["status"], "prepared", result["errors"])
        props = result["notion"]["properties"]
        self.assertEqual(props["Project Name"], "second brain")
        self.assertEqual(props["Default Tags"], "second-brain\nnotion\nmcp")
        self.assertEqual(props["Status"], "active")

    def test_missing_project_name_blocks(self):
        result = prepare_project({"repo": "web-app"})
        self.assertEqual(result["status"], "blocked")
        self.assertTrue(any("project_name" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()

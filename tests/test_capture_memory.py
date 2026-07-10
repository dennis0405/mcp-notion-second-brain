import unittest

from scripts.capture_memory import prepare_record


class CaptureMemoryTests(unittest.TestCase):
    def test_prepare_record_outputs_notion_payload(self):
        result = prepare_record(
            {
                "title": "Remember middleware gotcha",
                "memory_type": "gotcha",
                "repo": "web-app",
                "summary": "Middleware matcher must exclude auth callback routes. Keep literal value EXAMPLE_USER_SUPPLIED_VALUE if user supplied it.",
                "retrieval_hints": ["middleware matcher", "auth callback"],
                "tags": ["middleware", "auth", "new-freeform-tag"],
                "transcript_path": "/tmp/session.jsonl",
                "project_name": "web app",
                "project_page_url": "https://example.com/notion/project-page",
            }
        )
        self.assertEqual(result["status"], "prepared", result["errors"])
        self.assertIn("properties", result["notion"])
        self.assertEqual(result["notion"]["properties"]["Title"], "Remember middleware gotcha")
        self.assertIn("EXAMPLE_USER_SUPPLIED_VALUE", result["notion"]["content"])
        self.assertIn("transcript_path", result["notion"]["content"])
        self.assertEqual(result["notion"]["properties"]["Storage Mode"], "stored-as-provided")
        self.assertEqual(result["notion"]["properties"]["Tags"], "middleware\nauth\nnew-freeform-tag")
        self.assertEqual(
            result["notion"]["properties"]["Project"],
            "[\"https://example.com/notion/project-page\"]",
        )


if __name__ == "__main__":
    unittest.main()

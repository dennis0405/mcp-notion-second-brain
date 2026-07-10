import unittest

from scripts.duplicate_detection import compute_duplicate_key


class DuplicateDetectionTests(unittest.TestCase):
    def test_project_name_changes_duplicate_key(self):
        base = {
            "title": "Remember auth matcher",
            "memory_type": "gotcha",
            "repo": "web-app",
            "related_files": ["src/middleware.ts"],
        }
        first = compute_duplicate_key(dict(base, project_name="alpha"))
        second = compute_duplicate_key(dict(base, project_name="beta"))
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()

import unittest

from scripts.duplicate_detection import compute_duplicate_key
from scripts.memory_schema import normalize_record, validate_record


def valid_record():
    record = normalize_record(
        {
            "title": "Fix auth redirect loop",
            "memory_type": "bugfix",
            "repo": "web-app",
            "body_markdown": "## TL;DR\n\nFixed redirect loop.",
            "retrieval_hints": ["auth redirect", "middleware"],
        }
    )
    record["duplicate_key"] = compute_duplicate_key(record)
    return record


class MemorySchemaTests(unittest.TestCase):
    def test_valid_record_passes(self):
        result = validate_record(valid_record())
        self.assertTrue(result.ok, result.errors)

    def test_stop_hook_source_kind_rejected(self):
        record = valid_record()
        record["source_kind"] = "stop-hook"
        result = validate_record(record)
        self.assertFalse(result.ok)
        self.assertTrue(any("source_kind" in error for error in result.errors))

    def test_session_start_source_kind_rejected(self):
        record = valid_record()
        record["source_kind"] = "session-start"
        result = validate_record(record)
        self.assertFalse(result.ok)
        self.assertTrue(any("source_kind" in error for error in result.errors))

    def test_raw_transcript_reference_field_rejected(self):
        record = valid_record()
        record["transcript_path"] = "/tmp/raw.jsonl"
        result = validate_record(record)
        self.assertFalse(result.ok)
        self.assertTrue(any("raw transcript" in error for error in result.errors))

    def test_invalid_storage_mode_rejected(self):
        record = valid_record()
        record["storage_mode"] = "redacted"
        result = validate_record(record)
        self.assertFalse(result.ok)
        self.assertTrue(any("storage_mode" in error for error in result.errors))

    def test_arbitrary_tags_allowed(self):
        record = valid_record()
        record["tags"] = [f"tag-{index}" for index in range(30)]
        result = validate_record(record)
        self.assertTrue(result.ok, result.errors)


if __name__ == "__main__":
    unittest.main()

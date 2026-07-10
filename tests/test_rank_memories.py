import unittest

from scripts.rank_memories import rank_memories, score_memory


class RankMemoriesTests(unittest.TestCase):
    def test_repo_match_required(self):
        record = {"repo": "api", "status": "active", "memory_type": "bugfix"}
        self.assertLess(score_memory(record, {"repo": "web"}), 0)

    def test_project_match_can_rank_without_repo(self):
        record = {"project_name": "second brain", "status": "active", "memory_type": "architecture"}
        self.assertGreater(score_memory(record, {"project_name": "second brain"}), 0)

    def test_pinned_boosts_score(self):
        base = {"repo": "api", "status": "active", "memory_type": "decision", "pinned": False}
        pinned = dict(base, pinned=True)
        context = {"repo": "api"}
        self.assertGreater(score_memory(pinned, context), score_memory(base, context))

    def test_stale_excluded(self):
        records = [
            {"title": "old", "repo": "api", "status": "stale", "memory_type": "gotcha"},
            {"title": "new", "repo": "api", "status": "active", "memory_type": "gotcha"},
        ]
        ranked = rank_memories(records, {"repo": "api"})
        self.assertEqual([record["title"] for record in ranked], ["new"])

    def test_path_overlap_scores(self):
        record = {
            "repo": "api",
            "status": "active",
            "memory_type": "bugfix",
            "related_files": ["src/auth/session.ts"],
        }
        context = {"repo": "api", "changed_files": ["src/auth/session.ts"]}
        self.assertGreaterEqual(score_memory(record, context), 70)


if __name__ == "__main__":
    unittest.main()

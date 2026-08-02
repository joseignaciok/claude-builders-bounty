import unittest

from changelog import classify, render


class ChangelogTests(unittest.TestCase):
    def test_conventional_commit_categories(self):
        self.assertEqual(classify("feat: add a parser"), ("Added", "add a parser"))
        self.assertEqual(classify("fix(cli): handle empty history"), ("Fixed", "handle empty history"))
        self.assertEqual(classify("revert: remove unsafe mode"), ("Removed", "remove unsafe mode"))

    def test_unknown_subjects_are_kept(self):
        self.assertEqual(classify("Initial repository import"), ("Changed", "Initial repository import"))

    def test_render_contains_all_sections(self):
        rendered = render(
            {
                "Added": ["- add parser (`abc1234`)"],
                "Fixed": [],
                "Changed": [],
                "Removed": [],
            },
            "v1.0.0",
        )
        self.assertIn("since `v1.0.0`", rendered)
        self.assertIn("## Added", rendered)
        self.assertIn("- add parser (`abc1234`)", rendered)
        self.assertIn("## Removed", rendered)


if __name__ == "__main__":
    unittest.main()

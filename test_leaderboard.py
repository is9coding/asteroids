import tempfile
import unittest
from pathlib import Path

from leaderboard import append_name_character, load_leaderboard, record_score


class LeaderboardTests(unittest.TestCase):
    def test_missing_file_starts_with_empty_leaderboard(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(load_leaderboard(Path(directory) / "scores.json"), [])

    def test_record_score_sorts_and_keeps_only_top_five(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scores.json"
            for name, score in [
                ("Al", 10),
                ("Bo", 30),
                ("Cy", 20),
                ("De", 40),
                ("Ed", 50),
                ("Fr", 5),
            ]:
                entries, made_leaderboard = record_score(name, score, path)

            self.assertFalse(made_leaderboard)
            self.assertEqual(
                [entry["score"] for entry in entries],
                [50, 40, 30, 20, 10],
            )
            self.assertEqual(load_leaderboard(path), entries)

    def test_new_high_score_is_reported_as_ranked(self):
        with tempfile.TemporaryDirectory() as directory:
            entries, made_leaderboard = record_score(
                "Win", 100, Path(directory) / "scores.json"
            )

            self.assertTrue(made_leaderboard)
            self.assertEqual(entries[0], {"name": "Win", "score": 100})

    def test_invalid_json_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scores.json"
            path.write_text("{invalid", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Invalid leaderboard file"):
                load_leaderboard(path)

    def test_name_and_score_are_validated(self):
        with self.assertRaises(ValueError):
            record_score("   ", 1, Path("unused.json"))
        with self.assertRaises(ValueError):
            record_score("Alex", -1, Path("unused.json"))

    def test_name_input_ignores_leading_and_repeated_spaces(self):
        self.assertEqual(append_name_character("", " "), "")
        self.assertEqual(append_name_character("A", " "), "A ")
        self.assertEqual(append_name_character("A ", " "), "A ")
        self.assertEqual(append_name_character("A ", "B"), "A B")

    def test_name_input_counts_non_space_characters_toward_limit(self):
        name = append_name_character("", "A")
        name = append_name_character(name, "B")
        name = append_name_character(name, "C")

        self.assertEqual(append_name_character(name, "D"), name)


if __name__ == "__main__":
    unittest.main()

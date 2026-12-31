import unittest

from constants import ASTEROID_MIN_RADIUS
from main import get_asteroid_score


class AsteroidScoreTests(unittest.TestCase):
    def test_small_asteroid_is_worth_four_points(self):
        self.assertEqual(get_asteroid_score(ASTEROID_MIN_RADIUS), 4)

    def test_medium_asteroid_is_worth_two_points(self):
        self.assertEqual(get_asteroid_score(ASTEROID_MIN_RADIUS * 2), 2)

    def test_large_asteroid_is_worth_one_point(self):
        self.assertEqual(get_asteroid_score(ASTEROID_MIN_RADIUS * 3), 1)


if __name__ == "__main__":
    unittest.main()

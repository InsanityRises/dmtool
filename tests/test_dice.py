import unittest
import dice
from unittest.mock import patch
from constants import (STATS, MIN_TOTAL, MAX_TOTAL)


class TestDice(unittest.TestCase):
    def test_d100(self):
       results = dice.d100(1)

       self.assertIsInstance(results, list)
       self.assertEqual(len(results), 1)
       self.assertTrue(all(1 <= roll <= 100 for roll in results))

    def test_d20(self):
       results = dice.d20(10)

       self.assertIsInstance(results, list)
       self.assertEqual(len(results), 10)
       self.assertTrue(all(1 <= roll <= 20 for roll in results))

    def test_d12(self):
       results = dice.d12(5)

       self.assertIsInstance(results, list)
       self.assertEqual(len(results), 5)
       self.assertTrue(all(1 <= roll <= 12 for roll in results))

    def test_d10(self):
       results = dice.d10(8)

       self.assertIsInstance(results, list)
       self.assertEqual(len(results), 8)
       self.assertTrue(all(1 <= roll <= 10 for roll in results))

    def test_d8(self):
       results = dice.d8(20)

       self.assertIsInstance(results, list)
       self.assertEqual(len(results), 20)
       self.assertTrue(all(1 <= roll <= 8 for roll in results))

    def test_d6(self):
       results = dice.d6(10)

       self.assertIsInstance(results, list)
       self.assertEqual(len(results), 10)
       self.assertTrue(all(1 <= roll <= 6 for roll in results))

    def test_d4(self):
       results = dice.d4(3)

       self.assertIsInstance(results, list)
       self.assertEqual(len(results), 3)
       self.assertTrue(all(1 <= roll <= 4 for roll in results))

    def test_ability_scores(self):
       results = dice.ability_scores()

       self.assertIsInstance(results, int)
       self.assertTrue(3 <= results <= 18)

    def test_roll_ability_scores_min(self):
       with patch("dice.ability_scores", return_value=18):
            scores = dice.roll_ability_scores(MIN_TOTAL)

       self.assertIsInstance(scores, dict)
       self.assertEqual(list(scores.keys()), STATS)
       self.assertTrue(all(3<= score <= 18 for score in scores.values()))
       self.assertGreaterEqual(sum(scores.values()), MIN_TOTAL)

    def test_roll_ability_scores_max(self):
       with patch("dice.ability_scores", return_value=18):
            scores = dice.roll_ability_scores(MAX_TOTAL)

       self.assertIsInstance(scores, dict)
       self.assertEqual(list(scores.keys()), STATS)
       self.assertTrue(all(3<= score <= 18 for score in scores.values()))
       self.assertEqual(sum(scores.values()), MAX_TOTAL)

    def test_roll_ability_scores_low(self):
       with self.assertRaises(ValueError):
            dice.roll_ability_scores(MIN_TOTAL - 5)

       

    def test_roll_ability_scores_high(self):
       with self.assertRaises(ValueError):
            dice.roll_ability_scores(MAX_TOTAL + 5)

       


if __name__ == "__main__":
    unittest.main()
import unittest
from scripts.analysis import calculate_mean, calculate_median, perform_hypothesis_test

class TestAnalysisFunctions(unittest.TestCase):

    def setUp(self):
        self.data = [1, 2, 3, 4, 5]

    def test_calculate_mean(self):
        result = calculate_mean(self.data)
        expected = 3.0
        self.assertEqual(result, expected)

    def test_calculate_median(self):
        result = calculate_median(self.data)
        expected = 3.0
        self.assertEqual(result, expected)

    def test_perform_hypothesis_test(self):
        result = perform_hypothesis_test(self.data, 3)
        expected = True  # Adjust based on the actual expected outcome
        self.assertEqual(result, expected)

if __name__ == '__main__':
    unittest.main()
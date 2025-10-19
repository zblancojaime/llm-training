import unittest
from scripts.data_processing import load_data, clean_data, transform_data

class TestDataProcessing(unittest.TestCase):

    def setUp(self):
        self.data = load_data('data/dataset.json')

    def test_clean_data(self):
        cleaned_data = clean_data(self.data)
        self.assertIsNotNone(cleaned_data)
        self.assertGreater(len(cleaned_data), 0)

    def test_transform_data(self):
        transformed_data = transform_data(self.data)
        self.assertIsNotNone(transformed_data)
        self.assertIn('transformed_column', transformed_data.columns)

if __name__ == '__main__':
    unittest.main()
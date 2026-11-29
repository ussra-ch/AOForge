import unittest

from analyzer import read_tender
from unittest.mock import patch


class TestReadTender(unittest.TestCase):
    def test_extracts_text_and_page_number(self):
        result = read_tender("tender.pdf")

        self.assertIn("--- Page 1 ---", result)
        self.assertIn("plateforme", result.lower())
    @patch("analyzer.PdfReader")
    def test_rejects_pdf_without_readable_text(self, mock_reader):
        mock_reader.return_value.pages = []

        with self.assertRaises(ValueError):
            read_tender("unused.pdf")


if __name__ == "__main__":
    unittest.main()
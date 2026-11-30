import unittest

from analyzer import read_tender, extract_requirements

from unittest.mock import patch, MagicMock


class TestReadTender(unittest.TestCase):
    def test_extracts_text_and_page_number(self):
        result, empty_pages = read_tender("tender.pdf")

        self.assertIn("--- Page 1 ---", result)
        self.assertIn("plateforme", result.lower())
        self.assertEqual(empty_pages, [])
    @patch("analyzer.PdfReader")
    def test_rejects_pdf_without_readable_text(self, mock_reader):
        mock_reader.return_value.pages = []

        with self.assertRaises(ValueError):
            read_tender("unused.pdf")
    
    @patch("analyzer.PdfReader")
    def test_reports_pages_without_readable_text(self, mock_reader):
        readable_page = MagicMock()
        readable_page.extract_text.return_value = "Exigence de test"

        scanned_page = MagicMock()
        scanned_page.extract_text.return_value = ""

        mock_reader.return_value.pages = [readable_page, scanned_page]

        text, empty_pages = read_tender("unused.pdf")

        self.assertIn("--- Page 1 ---", text)
        self.assertIn("Exigence de test", text)
        self.assertEqual(empty_pages, [2])


class TestExtractRequirements(unittest.TestCase):
    @patch("analyzer.Agent")
    def test_returns_requirements_from_valid_json(self, mock_agent):
        mock_agent.return_value.run.return_value = '["Exigence 1", "Exigence 2"]'

        result = extract_requirements("Texte du tender")

        self.assertEqual(result, ["Exigence 1", "Exigence 2"])

    @patch("analyzer.Agent")
    def test_rejects_invalid_json(self, mock_agent):
        mock_agent.return_value.run.return_value = "Ce n'est pas du JSON"

        with self.assertRaises(ValueError):
            extract_requirements("Texte du tender")

    @patch("analyzer.Agent")
    def test_rejects_a_list_containing_non_strings(self, mock_agent):
        mock_agent.return_value.run.return_value = '["Exigence 1", 42]'

        with self.assertRaises(ValueError):
            extract_requirements("Texte du tender")



if __name__ == "__main__":
    unittest.main()
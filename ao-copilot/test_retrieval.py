import unittest

from retrieval import search_chunks, split_into_chunks, search_chunks_hybrid
from unittest.mock import MagicMock, patch


class TestRetrieval(unittest.TestCase):
    def setUp(self):
        self.company_text = (
            "Atlas Digital développe des plateformes web.\n\n"
            "L'entreprise possède une attestation fiscale valide.\n\n"
            "L'entreprise a réalisé deux projets similaires."
        )
        self.chunks = split_into_chunks(self.company_text)

    def test_splits_paragraphs(self):
        self.assertEqual(len(self.chunks), 3)

    def test_finds_relevant_excerpt(self):
        results = search_chunks("attestation fiscale", self.chunks)

        self.assertTrue(results)
        self.assertIn("attestation fiscale", results[0])

    def test_returns_no_match_for_missing_topic(self):
        results = search_chunks("sauvegarde quotidienne", self.chunks)

        self.assertEqual(results, [])
    
    def test_finds_backup_evidence_with_different_wording(self):
        chunks = split_into_chunks(
            "Nous effectuons une sauvegarde de toutes les données chaque jour."
        )

        results = search_chunks(
            "Les données doivent être sauvegardées quotidiennement.",
            chunks,
        )

        self.assertTrue(results)
        
    
    def test_keyword_search_misses_related_words(self):
        chunks = split_into_chunks(
            "Nous réalisons une sauvegarde chaque jour."
        )

        results = search_chunks(
            "Les données doivent être sauvegardées quotidiennement.",
            chunks,
        )

        self.assertEqual(results, [])
        
        
        @patch("retrieval.search_chunks_semantic")
        @patch("retrieval.search_chunks")
        def test_hybrid_combines_results_without_duplicates(
            self, mock_keyword, mock_semantic
        ):
            mock_keyword.return_value = ["Extrait A"]
            mock_semantic.return_value = [
                (0.8, "Extrait A"),
                (0.7, "Extrait B"),
            ]

            results = search_chunks_hybrid(
                "question", ["Extrait A", "Extrait B"], MagicMock()
            )

            self.assertEqual(results, ["Extrait A", "Extrait B"])


if __name__ == "__main__":
    unittest.main()
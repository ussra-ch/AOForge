import unittest
from unittest.mock import MagicMock, patch

from workflow import build_workflow, executor


class TestWorkflow(unittest.TestCase):
    @patch("workflow.rerank_chunks")
    @patch("workflow.analyze_tender")
    @patch("workflow.search_chunks_hybrid")
    @patch("workflow.Agent")
    def test_graph_passes_information_between_steps(
        self, mock_agent, mock_search, mock_report, mock_rerank
    ):
        mock_agent.return_value.run.return_value = (
            '[{"action": "search_company_documents", '
            '"requirement": "Attestation fiscale valide"}, '
            '{"action": "record_tender_info", '
            '"requirement": "Date limite : 30 juin 2027, page 1"}]'
        )
        mock_search.return_value = ["Attestation fiscale valide disponible"]
        mock_rerank.return_value = ["Attestation fiscale valide disponible"]
        mock_report.return_value = "Rapport de test"
        reranker = MagicMock()

        result = build_workflow().invoke({
            "tender_text": "Texte AO",
            "company_text": "Attestation fiscale valide disponible",
            "company_filename": "company.txt",
            "embedding_model": MagicMock(),
            "plan": [],
            "evidence": [],
            "report": "",
            "reranker": reranker,
        })

        self.assertEqual(len(result["plan"]), 2)
        self.assertEqual(
            result["evidence"][0]["matches"],
            ["Attestation fiscale valide disponible"],
        )
        self.assertEqual(
            result["evidence"][1]["action"], "record_tender_info"
        )
        self.assertEqual(result["report"], "Rapport de test")
        mock_search.assert_called_once()
        mock_report.assert_called_once()
        report_arguments = mock_report.call_args.args
        evidence_sent_to_report = report_arguments[1]

        self.assertIn(
            "Information issue de l'appel d'offres : "
            "Date limite : 30 juin 2027, page 1",
            evidence_sent_to_report,
        )
        mock_rerank.assert_called_once_with(
            "Attestation fiscale valide",
            ["Attestation fiscale valide disponible"],
            reranker,
        )
    def test_executor_rejects_unknown_action(self):
        state = {
            "plan": [
                {
                    "action": "unknown_action",
                    "requirement": "Une exigence",
                }
            ],
            "company_text": "Informations entreprise",
            "embedding_model": MagicMock(),
        }

        with self.assertRaisesRegex(ValueError, "Action inconnue"):
            executor(state)


if __name__ == "__main__":
    unittest.main()
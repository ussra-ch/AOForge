import unittest
from unittest.mock import MagicMock, patch

from agent import Agent


class TestAgent(unittest.TestCase):
    @patch("agent.OpenAI")
    def test_run_sends_messages_and_returns_answer(self, mock_openai):
        mock_client = mock_openai.return_value
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Réponse test"
        mock_client.chat.completions.create.return_value = mock_response

        agent = Agent(system_prompt="Instructions test", model="model-test")
        result = agent.run("Message test")

        self.assertEqual(result, "Réponse test")
        mock_client.chat.completions.create.assert_called_once_with(
            model="model-test",
            messages=[
                {"role": "system", "content": "Instructions test"},
                {"role": "user", "content": "Message test"},
            ],
        )
        
        @patch("tools.search_company_documents")
        @patch("agent.OpenAI")
        def test_run_with_search_executes_requested_tool(
            self, mock_openai, mock_search
        ):
            mock_client = mock_openai.return_value

            tool_call = MagicMock()
            tool_call.id = "call_1"
            tool_call.function.name = "search_company_documents"
            tool_call.function.arguments = '{"query": "attestation fiscale"}'

            first_response = MagicMock()
            first_response.choices[0].message.tool_calls = [tool_call]

            final_response = MagicMock()
            final_response.choices[0].message.content = "Attestation trouvée."

            mock_client.chat.completions.create.side_effect = [
                first_response,
                final_response,
            ]
            mock_search.return_value = "Attestation fiscale valide."

            agent = Agent(system_prompt="Recherche", model="model-test")
            embedding_model = MagicMock()
            result = agent.run_with_search(
                "Question", "Texte entreprise", embedding_model, embedding_model
            )

            mock_search.assert_called_once_with(
                "attestation fiscale", "Texte entreprise"
            )
            self.assertEqual(result, "Attestation trouvée.")

            second_call = mock_client.chat.completions.create.call_args_list[1]
            messages = second_call.kwargs["messages"]
            self.assertEqual(messages[-1]["tool_call_id"], "call_1")
            self.assertEqual(messages[-1]["content"], "Attestation fiscale valide.")
            
    @patch("agent.OpenAI")
    def test_run_rejects_empty_response(self, mock_openai):
            mock_response = MagicMock()
            mock_response.choices[0].message.content = None
            mock_openai.return_value.chat.completions.create.return_value = (
                mock_response
            )

            agent = Agent(system_prompt="Instructions test", model="model-test")

            with self.assertRaises(ValueError):
                agent.run("Message test")
                
    @patch("agent.OpenAI")
    def test_run_with_search_sends_conversation_history(self, mock_openai):
        mock_client = mock_openai.return_value

        first_response = MagicMock()
        first_response.choices[0].message.tool_calls = []

        mock_client.chat.completions.create.return_value = first_response

        history = [
            {"role": "user", "content": "A-t-elle une attestation fiscale ?"},
            {"role": "assistant", "content": "Oui, elle en possède une."},
        ]

        agent = Agent(system_prompt="Instructions", model="model-test")
        agent.run_with_search(
            "Est-elle valide ?",
            "Attestation fiscale valide.",
            MagicMock(),
            history=history,
        )

        call = mock_client.chat.completions.create.call_args
        messages = call.kwargs["messages"]

        self.assertEqual(messages[1:3], history)
        self.assertEqual(messages[3]["content"], "Est-elle valide ?")


if __name__ == "__main__":
    unittest.main()
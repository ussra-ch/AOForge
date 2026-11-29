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


if __name__ == "__main__":
    unittest.main()
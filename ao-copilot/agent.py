import os

from dotenv import load_dotenv
from openai import OpenAI
import json
from tools import SEARCH_TOOL, search_company_documents


load_dotenv()


class Agent:
    def __init__(self, system_prompt, model="openrouter/free"):
        self.system_prompt = system_prompt
        self.model = model
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )

    def run(self, user_message):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        content = response.choices[0].message.content

        if not content or not content.strip():
            raise ValueError(
                "Le modèle a renvoyé une réponse vide. Veuillez réessayer."
            )

        return content
    
    def run_with_search(self, user_message, company_text, model, history=None):
        messages = [
            {"role": "system", "content": self.system_prompt},
            *(history or []),
            {"role": "user", "content": user_message},
        ]

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=[SEARCH_TOOL],
            tool_choice="required",
        )

        assistant_message = response.choices[0].message
        messages.append(assistant_message)

        if assistant_message.tool_calls:
            for tool_call in assistant_message.tool_calls:
                arguments = json.loads(tool_call.function.arguments)

                if tool_call.function.name == "search_company_documents":
                    result = search_company_documents(
                        arguments["query"], company_text, model
                    )
                else:
                    result = "Outil inconnu."

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                })

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
            )
            return response.choices[0].message.content

        content = assistant_message.content or ""

        if "<tool_call>" in content:
            return (
                "Le modèle n'a pas correctement appelé l'outil de recherche. "
                "Veuillez réessayer."
            )

        return content
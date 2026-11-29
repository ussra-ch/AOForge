import os

from dotenv import load_dotenv
from openai import OpenAI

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
        return response.choices[0].message.content
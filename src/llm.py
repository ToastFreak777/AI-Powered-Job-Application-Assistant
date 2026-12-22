from ollama import Client
from src.config import config


class LocalLLM:

    def __init__(self):
        connection = config["connection"]

        self.client = Client(
            host=connection["base_url"], timeout=connection.get("timeout", 120)
        )

        self.model = config["models"]["default"]
        self.available_models = config["models"]["available"]
        self.options = config["generation"]
        self.system_prompt = config["prompts"]["default"]

    def chat(self, prompt: str, model: str = None):
        selected_model = model or self.model

        if selected_model not in self.available_models:
            raise ValueError(f"Model not configured: {selected_model}")

        response = self.client.chat(
            model=selected_model,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": prompt},
            ],
            options={
                key: value
                for key, value in self.options.items()
                if key not in ("think", "stream")
            },
            think=self.options.get("think", False),
            stream=self.options.get("stream", False),
        )

        if self.options.get("stream", False):
            return response

        return response.message.content

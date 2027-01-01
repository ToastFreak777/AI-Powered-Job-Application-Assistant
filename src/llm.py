import logging

from ollama import ChatResponse, Client

from src.config import config

logger = logging.getLogger(__name__)


class LocalLLM:

    def __init__(self):
        connection = config["connection"]

        self.client = Client(
            host=connection["base_url"], timeout=connection.get("timeout", 120)
        )

        self.model = config["models"]["default"]
        self.available_models = config["models"]["available"]
        self.options = config["generation"]
        self.system_prompt = config["prompts"]["assistant"]

    def chat(
        self,
        prompt: str,
        system_prompt: str | None = None,
        format: str | dict | None = None,
    ) -> ChatResponse:
        system_prompt = system_prompt or self.system_prompt

        logger.info(f"Prompt: {len(prompt)} characters")
        logger.info(f"System prompt: {len(system_prompt)} characters")
        logger.info(
            f"Total prompt length: {len(prompt) + len(system_prompt)} characters"
        )

        response: ChatResponse = self.client.chat(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            format=format,
            options={
                key: value
                for key, value in self.options.items()
                if key not in ("think", "stream")
            },
            think=self.options.get("think", False),
            stream=self.options.get("stream", False),
        )

        logger.info(f"Prompt tokens: {getattr(response, 'prompt_eval_count', None)}")
        logger.info(f"Generated tokens: {getattr(response, 'eval_count', None)}")

        return response

    def switch_model(self, model: str):
        if model not in self.available_models:
            raise ValueError(f"Model not configured: {model}")

        self.model = model

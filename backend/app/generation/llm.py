from typing import List

import anthropic

from app.config import settings


class LLMClient:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.anthropic_model

    async def generate(self, system_prompt: str, messages: List[dict]) -> str:
        """Generate a response using Claude API with conversation history."""
        message = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=system_prompt,
            messages=messages,
        )
        return message.content[0].text

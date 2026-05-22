"""Base reviewer agent."""
from abc import ABC, abstractmethod
from typing import AsyncGenerator
from engine.llm import chat_completion, chat_completion_stream


class BaseReviewer(ABC):
    agent_id: str = "base"
    name: str = "Base Reviewer"
    icon: str = "🔍"

    @abstractmethod
    def system_prompt(self) -> str:
        ...

    async def run(self, code: str, context: dict | None = None) -> str:
        context = context or {}
        user_prompt = self._build_prompt(code, context)
        return await chat_completion(self.system_prompt(), [{"role": "user", "content": user_prompt}])

    async def run_stream(self, code: str, context: dict | None = None) -> AsyncGenerator[str, None]:
        context = context or {}
        user_prompt = self._build_prompt(code, context)
        async for chunk in chat_completion_stream(self.system_prompt(), [{"role": "user", "content": user_prompt}]):
            yield chunk

    def _build_prompt(self, code: str, context: dict) -> str:
        lang = context.get("language", "unknown")
        filename = context.get("filename", "unknown")
        return f"文件: {filename}\n语言: {lang}\n\n代码:\n```{lang}\n{code}\n```"

"""Lightweight in-process message bus."""
import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Awaitable


@dataclass
class Message:
    sender: str
    recipient: str
    content: Any
    msg_type: str = "task"
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class MessageBus:
    def __init__(self):
        self._subscribers: dict[str, list[Callable[[Message], Awaitable[None]]]] = {}
        self._history: list[Message] = []

    def subscribe(self, agent_id: str, handler: Callable[[Message], Awaitable[None]]):
        self._subscribers.setdefault(agent_id, []).append(handler)

    async def publish(self, message: Message):
        self._history.append(message)
        for handler in self._subscribers.get(message.recipient, []):
            asyncio.create_task(handler(message))

    def get_history(self, limit: int = 100) -> list[Message]:
        return self._history[-limit:]


bus = MessageBus()

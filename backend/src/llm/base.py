from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncIterator


@dataclass
class LLMMessage:
    role: str
    content: str


@dataclass
class LLMConfig:
    model: str = "qwen3:8b"
    temperature: float = 0.1
    max_tokens: int = 4096
    timeout: int = 120
    max_retries: int = 3


class LLMError(Exception):
    def __init__(self, message: str, code: int = 5002):
        self.code = code
        super().__init__(message)


class LLMBase(ABC):
    config: LLMConfig

    def __init__(self, config: LLMConfig | None = None):
        self.config = config or LLMConfig()

    @abstractmethod
    async def chat(self, messages: list[LLMMessage], config: LLMConfig | None = None) -> str:
        ...

    @abstractmethod
    async def chat_stream(self, messages: list[LLMMessage], config: LLMConfig | None = None) -> AsyncIterator[str]:
        ...

    def count_tokens(self, text: str) -> int:
        return len(text) // 2

    def _merge_config(self, override: LLMConfig | None) -> LLMConfig:
        if override is None:
            return self.config
        merged = LLMConfig(
            model=override.model or self.config.model,
            temperature=override.temperature if override.temperature is not None else self.config.temperature,
            max_tokens=override.max_tokens or self.config.max_tokens,
            timeout=override.timeout or self.config.timeout,
            max_retries=override.max_retries or self.config.max_retries,
        )
        return merged

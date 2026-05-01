import os

from .base import LLMBase, LLMConfig, LLMError, LLMMessage
from .ollama import OllamaLLM
from .cloud import CloudLLM


def create_llm(config: LLMConfig | None = None) -> LLMBase:
    provider = os.getenv("LLM_PROVIDER", "ollama").lower()

    if provider == "ollama":
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        cfg = config or LLMConfig(model=os.getenv("OLLAMA_MODEL", "qwen3:8b"))
        return OllamaLLM(config=cfg, base_url=base_url)

    elif provider == "cloud":
        api_key = os.getenv("OPENAI_API_KEY", "")
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        cfg = config or LLMConfig(model=model)
        return CloudLLM(config=cfg, api_key=api_key, base_url=base_url, model=model)

    else:
        raise LLMError(f"未知的 LLM 供应商: {provider}")


__all__ = ["LLMBase", "LLMConfig", "LLMError", "LLMMessage", "OllamaLLM", "CloudLLM", "create_llm"]

import json
from typing import AsyncIterator

import httpx

from .base import LLMBase, LLMConfig, LLMError, LLMMessage


class OllamaLLM(LLMBase):
    def __init__(self, config: LLMConfig | None = None, base_url: str = "http://localhost:11434"):
        super().__init__(config)
        self.base_url = base_url.rstrip("/")

    async def chat(self, messages: list[LLMMessage], config: LLMConfig | None = None) -> str:
        cfg = self._merge_config(config)
        payload = {
            "model": cfg.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
            "options": {
                "temperature": cfg.temperature,
                "num_predict": cfg.max_tokens,
            },
        }

        last_error: Exception | None = None
        url = f"{self.base_url}/api/chat"

        for attempt in range(cfg.max_retries):
            try:
                async with httpx.AsyncClient(timeout=cfg.timeout) as client:
                    resp = await client.post(url, json=payload)
                    resp.raise_for_status()
                    data = resp.json()
                    return data.get("message", {}).get("content", "")
            except httpx.TimeoutException as e:
                last_error = LLMError(f"Ollama 请求超时 (尝试 {attempt + 1}/{cfg.max_retries})")
                if attempt < cfg.max_retries - 1:
                    continue
                raise last_error from e
            except httpx.HTTPStatusError as e:
                raise LLMError(f"Ollama 返回错误: {e.response.status_code}") from e
            except Exception as e:
                raise LLMError(f"Ollama 调用失败: {e}") from e

    async def chat_stream(self, messages: list[LLMMessage], config: LLMConfig | None = None) -> AsyncIterator[str]:
        cfg = self._merge_config(config)
        payload = {
            "model": cfg.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": True,
            "options": {
                "temperature": cfg.temperature,
                "num_predict": cfg.max_tokens,
            },
        }

        url = f"{self.base_url}/api/chat"

        try:
            async with httpx.AsyncClient(timeout=cfg.timeout) as client:
                async with client.stream("POST", url, json=payload) as resp:
                    resp.raise_for_status()
                    async for line in resp.aiter_lines():
                        if not line.strip():
                            continue
                        try:
                            chunk = json.loads(line)
                            content = chunk.get("message", {}).get("content", "")
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue
        except httpx.TimeoutException as e:
            raise LLMError("Ollama 流式请求超时") from e
        except httpx.HTTPStatusError as e:
            raise LLMError(f"Ollama 流式返回错误: {e.response.status_code}") from e
        except Exception as e:
            raise LLMError(f"Ollama 流式调用失败: {e}") from e

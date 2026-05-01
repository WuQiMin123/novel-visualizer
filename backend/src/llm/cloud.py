from typing import AsyncIterator

import httpx

from .base import LLMBase, LLMConfig, LLMError, LLMMessage


class CloudLLM(LLMBase):
    def __init__(
        self,
        config: LLMConfig | None = None,
        api_key: str = "",
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4o-mini",
    ):
        super().__init__(config)
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.config.model = model

    async def chat(self, messages: list[LLMMessage], config: LLMConfig | None = None) -> str:
        cfg = self._merge_config(config)
        payload = {
            "model": cfg.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": cfg.temperature,
            "max_tokens": cfg.max_tokens,
            "stream": False,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        last_error: Exception | None = None
        url = f"{self.base_url}/chat/completions"

        for attempt in range(cfg.max_retries):
            try:
                async with httpx.AsyncClient(timeout=cfg.timeout) as client:
                    resp = await client.post(url, json=payload, headers=headers)
                    resp.raise_for_status()
                    data = resp.json()
                    choices = data.get("choices", [])
                    if not choices:
                        raise LLMError("API 返回空 choices")
                    content = choices[0].get("message", {}).get("content", "")
                    print(f"[LLM_RAW] {content[:500]}")
                    return content
            except httpx.TimeoutException as e:
                last_error = LLMError(f"Cloud API 请求超时 (尝试 {attempt + 1}/{cfg.max_retries})")
                if attempt < cfg.max_retries - 1:
                    continue
                raise last_error from e
            except httpx.HTTPStatusError as e:
                body = e.response.text[:200]
                raise LLMError(f"Cloud API 返回错误 [{e.response.status_code}]: {body}") from e
            except LLMError:
                raise
            except Exception as e:
                raise LLMError(f"Cloud API 调用失败: {e}") from e

    async def chat_stream(self, messages: list[LLMMessage], config: LLMConfig | None = None) -> AsyncIterator[str]:
        cfg = self._merge_config(config)
        payload = {
            "model": cfg.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": cfg.temperature,
            "max_tokens": cfg.max_tokens,
            "stream": True,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        url = f"{self.base_url}/chat/completions"

        try:
            async with httpx.AsyncClient(timeout=cfg.timeout) as client:
                async with client.stream("POST", url, json=payload, headers=headers) as resp:
                    resp.raise_for_status()
                    async for line in resp.aiter_lines():
                        if not line.startswith("data: "):
                            continue
                        data_str = line[6:].strip()
                        if data_str == "[DONE]":
                            break
                        import json
                        try:
                            chunk = json.loads(data_str)
                            delta = chunk.get("choices", [{}])[0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue
        except httpx.TimeoutException as e:
            raise LLMError("Cloud API 流式请求超时") from e
        except httpx.HTTPStatusError as e:
            raise LLMError(f"Cloud API 流式返回错误: {e.response.status_code}") from e
        except Exception as e:
            raise LLMError(f"Cloud API 流式调用失败: {e}") from e

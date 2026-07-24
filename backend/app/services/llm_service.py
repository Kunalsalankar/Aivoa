"""Gemini LLM client with per-key rotation, model fallback, and cooldown handling."""

import asyncio
import re
import time
import logging

import google.generativeai as genai

from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class GeminiClient:
    """Manages Gemini API calls with multi-key rotation, model fallback, and per-key cooldown."""

    def __init__(self):
        self.api_keys = settings.api_key_list
        self.models = settings.model_list or ["models/gemini-2.5-flash"]
        self.cooldown_seconds = settings.gemini_cooldown_seconds
        self._current_key_index = 0
        self._current_model_index = 0
        self._key_last_call: dict[str, float] = {}
        self._lock = asyncio.Lock()

    @property
    def current_api_key(self) -> str:
        if not self.api_keys:
            return ""
        return self.api_keys[self._current_key_index % len(self.api_keys)]

    @property
    def current_model(self) -> str:
        return self.models[self._current_model_index % len(self.models)]

    def _rotate_key(self):
        if len(self.api_keys) > 1:
            self._current_key_index = (self._current_key_index + 1) % len(self.api_keys)

    def _rotate_model(self):
        self._current_model_index = (self._current_model_index + 1) % len(self.models)

    def _configure_client(self, api_key: str):
        genai.configure(api_key=api_key)

    async def _wait_for_key_cooldown(self, api_key: str):
        """Cooldown applies per API key — rotating keys skips unnecessary waits."""
        last = self._key_last_call.get(api_key, 0)
        elapsed = time.time() - last
        if elapsed < self.cooldown_seconds:
            await asyncio.sleep(self.cooldown_seconds - elapsed)

    async def generate(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.2,
        max_retries: int | None = None,
    ) -> str:
        if not self.api_keys:
            raise RuntimeError("No Gemini API keys configured. Set GEMINI_API_KEY in backend/.env")

        async with self._lock:
            total_keys = len(self.api_keys)
            total_models = len(self.models)
            attempts = max_retries or max(total_keys * total_models, 3)

            last_error: Exception | None = None
            start_key = self._current_key_index

            for attempt in range(attempts):
                api_key = self.current_api_key
                model_name = self.current_model

                try:
                    await self._wait_for_key_cooldown(api_key)
                    self._configure_client(api_key)
                    model = genai.GenerativeModel(
                        model_name=model_name,
                        system_instruction=system_instruction,
                    )
                    response = await asyncio.to_thread(
                        model.generate_content,
                        prompt,
                        generation_config=genai.types.GenerationConfig(
                            temperature=temperature,
                        ),
                    )
                    self._key_last_call[api_key] = time.time()
                    return response.text.strip()
                except Exception as e:
                    last_error = e
                    logger.warning(
                        "Gemini generate attempt %d failed with key=%s model=%s: %s",
                        attempt + 1,
                        api_key,
                        model_name,
                        str(e),
                    )
                    self._rotate_key()
                    if self._current_key_index == start_key:
                        self._rotate_model()
                    if attempt < attempts - 1:
                        await asyncio.sleep(min(2 ** (attempt % 3), 4))

            logger.error(
                "Gemini API failed after %d attempts (%d key(s), %d model(s)): %s",
                attempts,
                total_keys,
                total_models,
                str(last_error),
            )
            raise RuntimeError(
                f"Gemini API failed after {attempts} attempts "
                f"({total_keys} key(s), {total_models} model(s)): {last_error}"
            )

    async def generate_json(
        self,
        prompt: str,
        system_instruction: str | None = None,
    ) -> str:
        json_instruction = (
            "Respond ONLY with valid JSON. No markdown, no code fences, no explanation."
        )
        full_system = (
            f"{system_instruction}\n\n{json_instruction}"
            if system_instruction
            else json_instruction
        )
        return await self.generate(prompt, system_instruction=full_system, temperature=0.1)


gemini_client = GeminiClient()

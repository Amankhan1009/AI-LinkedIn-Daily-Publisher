"""LLM router with Gemini 2.5 Flash primary and Groq openai/gpt-oss-120b fallback."""

import logging
from typing import TypeVar
from google import genai
from google.genai import types
from groq import Groq
from pydantic import BaseModel
from src.config import get_settings

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class LLMRouter:
    """Calls Gemini first and falls back to Groq on failure."""

    def __init__(
        self,
        gemini_api_key: str | None = None,
        groq_api_key: str | None = None,
        gemini_model: str = "gemini-2.5-flash",
        groq_model: str = "openai/gpt-oss-120b",
    ) -> None:
        settings = get_settings()
        self.gemini_api_key = gemini_api_key if gemini_api_key is not None else settings.gemini_api_key
        self.groq_api_key = groq_api_key if groq_api_key is not None else settings.groq_api_key
        self.gemini_model = gemini_model
        self.groq_model = groq_model

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        temperature: float = 0.4,
    ) -> tuple[T, str]:
        """Return (parsed_model, provider_name) using Gemini with Groq fallback."""
        errors: list[str] = []

        if self.gemini_api_key:
            try:
                result = self._call_gemini(system_prompt, user_prompt, response_model, temperature)
                return result, f"gemini:{self.gemini_model}"
            except Exception as exc:
                logger.warning("Gemini failed (%s); falling back to Groq.", exc)
                errors.append(f"Gemini: {exc}")

        if self.groq_api_key:
            try:
                result = self._call_groq(system_prompt, user_prompt, response_model, temperature)
                return result, f"groq:{self.groq_model}"
            except Exception as exc:
                logger.error("Groq fallback also failed: %s", exc)
                errors.append(f"Groq: {exc}")

        raise RuntimeError("All LLM providers failed: " + " | ".join(errors or ["No API keys configured"]))

    def _call_gemini(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        temperature: float,
    ) -> T:
        client = genai.Client(api_key=self.gemini_api_key)
        response = client.models.generate_content(
            model=self.gemini_model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=temperature,
                response_mime_type="application/json",
                response_schema=response_model,
            ),
        )
        return response_model.model_validate_json(response.text)

    def _call_groq(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        temperature: float,
    ) -> T:
        client = Groq(api_key=self.groq_api_key)
        schema_hint = response_model.model_json_schema()
        full_system = (
            f"{system_prompt}\n\n"
            f"Return ONLY valid JSON matching this JSON schema:\n{schema_hint}"
        )
        completion = client.chat.completions.create(
            model=self.groq_model,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": full_system},
                {"role": "user", "content": user_prompt},
            ],
        )
        raw_json = completion.choices[0].message.content or "{}"
        return response_model.model_validate_json(raw_json)
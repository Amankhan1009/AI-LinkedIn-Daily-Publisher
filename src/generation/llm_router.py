"""LLM router with Gemini 3.5 Flash-Lite primary and Groq openai/gpt-oss-120b fallback."""

import json
import logging
import re
from typing import TypeVar
from google import genai
from google.genai import types
from groq import Groq
from pydantic import BaseModel
from src.config import get_settings

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


def _extract_json_block(text: str) -> str:
    """Extract the outermost JSON object from text if wrapped in markdown or prose."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    return match.group(0) if match else text


class LLMRouter:
    """Calls Gemini first and falls back to Groq on failure."""

    def __init__(
        self,
        gemini_api_key: str | None = None,
        groq_api_key: str | None = None,
        gemini_model: str = "gemini-3.5-flash-lite",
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
        prefer_groq: bool = False,
    ) -> tuple[T, str]:
        """Return (parsed_model, provider_name) using Gemini with Groq fallback."""
        errors: list[str] = []

        providers = [("groq", self._call_groq), ("gemini", self._call_gemini)] if prefer_groq else [("gemini", self._call_gemini), ("groq", self._call_groq)]
        for name, fn in providers:
            key = self.groq_api_key if name == "groq" else self.gemini_api_key
            model_name = self.groq_model if name == "groq" else self.gemini_model
            if not key:
                continue
            try:
                result = fn(system_prompt, user_prompt, response_model, temperature)
                return result, f"{name}:{model_name}"
            except Exception as exc:
                logger.warning("%s failed (%s); trying next provider.", name, exc)
                errors.append(f"{name}: {exc}")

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
        schema_json = json.dumps(response_model.model_json_schema(), indent=2)
        full_system = (
            f"{system_prompt}\n\n"
            f"Return ONLY valid JSON matching this JSON schema:\n{schema_json}"
        )
        messages = [
            {"role": "system", "content": full_system},
            {"role": "user", "content": user_prompt},
        ]
        try:
            completion = client.chat.completions.create(
                model=self.groq_model,
                temperature=temperature,
                response_format={"type": "json_object"},
                messages=messages,
            )
            raw_json = completion.choices[0].message.content or "{}"
        except Exception:
            completion = client.chat.completions.create(
                model=self.groq_model,
                temperature=temperature,
                messages=messages,
            )
            raw_json = _extract_json_block(completion.choices[0].message.content or "{}")

        return response_model.model_validate_json(raw_json)

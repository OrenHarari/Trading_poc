"""
Trading Agents - LLM Client
============================
Unified communication layer with all models.
Ollama and Gemini look the same from agents perspective.
"""

import os
import json
import requests
import time
from typing import Generator
from .config import ModelConfig, Provider


class LLMClient:
    """
    Unified client — agents don't need to know where the model runs.
    Abstracts Ollama, Gemini, etc. behind single interface.
    """

    def __init__(self, model_config: ModelConfig):
        self.cfg = model_config
        self._validate()

    def _validate(self):
        if self.cfg.provider == Provider.GEMINI:
            key = os.getenv(self.cfg.api_key_env)
            if not key:
                raise EnvironmentError(
                    f"חסר API key: הוסף {self.cfg.api_key_env} ל-.env"
                )

    def chat(self, system_prompt: str, user_message: str, verbose: bool = True) -> str:
        """
        Send message and get full response.
        Returns clean string without metadata.
        """
        start = time.time()

        if self.cfg.provider == Provider.OLLAMA:
            response = self._ollama_chat(system_prompt, user_message, verbose)
        elif self.cfg.provider == Provider.GEMINI:
            response = self._gemini_chat(system_prompt, user_message)
        else:
            raise ValueError(f"Provider לא נתמך: {self.cfg.provider}")

        elapsed = time.time() - start
        if verbose:
            tokens_est = len(response.split())
            print(f"   [{self.cfg.name}] {tokens_est} מילים · {elapsed:.1f}s")

        return response

    # ── Ollama ────────────────────────────────────────────────
    def _ollama_chat(self, system: str, user: str, verbose: bool) -> str:
        payload = {
            "model":  self.cfg.name,
            "stream": verbose,        # Stream for real-time output
            "options": {
                "temperature": self.cfg.temperature,
                "num_predict": self.cfg.max_tokens,
            },
            "messages": [
                {"role": "system",  "content": system},
                {"role": "user",    "content": user},
            ],
        }

        url = f"{self.cfg.base_url}/api/chat"

        if not verbose:
            r = requests.post(url, json=payload, timeout=300)
            r.raise_for_status()
            return r.json()["message"]["content"]

        # Streaming — print real-time
        full_response = []
        with requests.post(url, json=payload, stream=True, timeout=300) as r:
            r.raise_for_status()
            for line in r.iter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                token = chunk.get("message", {}).get("content", "")
                print(token, end="", flush=True)
                full_response.append(token)
                if chunk.get("done"):
                    print()  # Newline at end
                    break

        return "".join(full_response)

    # ── Gemini ────────────────────────────────────────────────
    def _gemini_chat(self, system: str, user: str) -> str:
        api_key = os.getenv(self.cfg.api_key_env)
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.cfg.name}:generateContent?key={api_key}"
        )

        payload = {
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"parts": [{"text": user}]}],
            "generationConfig": {
                "temperature":    self.cfg.temperature,
                "maxOutputTokens": self.cfg.max_tokens,
            },
        }

        r = requests.post(url, json=payload, timeout=120)
        r.raise_for_status()
        data = r.json()

        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError) as e:
            raise RuntimeError(f"תשובה לא צפויה מ-Gemini: {data}") from e


def extract_code_block(text: str) -> str:
    """
    Extract Python code from markdown code block.
    If no block — return raw text.
    """
    import re
    pattern = r"```(?:python)?\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    if matches:
        return matches[-1].strip()   # Last block — most recent
    return text.strip()


def extract_json_block(text: str) -> dict:
    """Extract JSON from LLM response (handles markdown code blocks)."""
    import re
    pattern = r"```(?:json)?\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    raw = matches[-1] if matches else text
    return json.loads(raw.strip())

import json
import re
import time
import os
from pydantic import BaseModel, ValidationError
from typing import Type, TypeVar

T = TypeVar("T", bound=BaseModel)

MAX_RETRIES = 3

# Detect which backend to use
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
USE_GROQ = bool(GROQ_API_KEY)

if USE_GROQ:
    from groq import Groq
    groq_client = Groq(api_key=GROQ_API_KEY)
    MODEL = "llama-3.1-8b-instant"
else:
    import ollama
    MODEL = "mistral"


def _strip_json(text: str) -> str:
    text = text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if match:
        return match.group(1).strip()
    return text


def call_llm(prompt: str, system: str = "", max_tokens: int = 1024) -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    if USE_GROQ:
        response = groq_client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.7,
        )
        return response.choices[0].message.content
    else:
        response = ollama.chat(
            model=MODEL,
            messages=messages,
            options={"num_predict": max_tokens, "temperature": 0.7},
        )
        return response["message"]["content"]


def call_structured(
    prompt: str,
    schema: Type[T],
    system: str = "",
    retries: int = MAX_RETRIES,
    max_tokens: int = 1024,
) -> T:
    schema_str = json.dumps(schema.model_json_schema(), indent=2)
    full_system = (
        f"{system}\n\n"
        f"You MUST respond with ONLY valid JSON that matches this schema. "
        f"No explanation, no markdown, no preamble.\n\nSchema:\n{schema_str}"
    )
    last_error = None
    for attempt in range(retries):
        try:
            raw = call_llm(prompt, system=full_system, max_tokens=max_tokens)
            cleaned = _strip_json(raw)
            data = json.loads(cleaned)
            return schema.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as e:
            last_error = e
            prompt = (
                f"{prompt}\n\n"
                f"Your previous response failed validation with this error:\n{e}\n"
                f"Fix the JSON and try again."
            )
            time.sleep(1)
    raise RuntimeError(
        f"LLM failed to produce valid {schema.__name__} after {retries} attempts. "
        f"Last error: {last_error}"
    )

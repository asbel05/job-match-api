import time
from collections.abc import AsyncGenerator

import tiktoken
from groq import AsyncGroq

from job_match_api.config import settings
from job_match_api.schemas.match import (
    MatchResponse,
    MatchResult,
    UsageInfo
)
from job_match_api.services.prompt_builder import build_messages

PRECIOS_POR_1M = {
    "openai/gpt-oss-120b": {"input": 0.33, "output": 0.71},
    "openai/gpt-oss-20b": {"input": 0.17, "output": 0.36},
}

_encoding = tiktoken.get_encoding("o200k_harmony")
_client = AsyncGroq(
    api_key=settings.groq_api_key,
    timeout=20.0,
    max_retries=2,
)


def contar_tokens_tiktoken(messages: list[dict[str, str]]) -> int:
    total = 0
    for message in messages:
        total += len(_encoding.encode(message["content"]))
    return total


def calcular_costo_usd(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    precios = PRECIOS_POR_1M.get(model, {"input": 0.33, "output": 0.71})
    costo = (prompt_tokens / 1_000_000) * \
        precios["input"] + (completion_tokens / 1_000_000 * precios["output"])
    return round(costo, 8)


def _build_match_json_schema() -> dict:
    schema = MatchResult.model_json_schema()
    schema["additionalProperties"] = False
    return schema


async def analyze_match(cv_texto: str, oferta_texto: str) -> MatchResponse:
    messages = build_messages(cv_texto, oferta_texto)
    tokens_estimados = contar_tokens_tiktoken(messages)

    inicio = time.perf_counter()
    completion = await _client.chat.completions.create(
        model=settings.groq_model,
        messages=messages,
        temperature=0,
        max_completion_tokens=1500,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "match_result",
                "strict": True,
                "schema": _build_match_json_schema()
            },
        },
    )
    latencia_ms = int((time.perf_counter() - inicio) * 1000)

    contenido_json = completion.choices[0].message.content
    resultado = MatchResult.model_validate_json(contenido_json)

    prompt_tokens = completion.usage.prompt_tokens
    completion_tokens = completion.usage.completion_tokens
    total_tokens = completion.usage.total_tokens

    uso = UsageInfo(
        model=settings.groq_model,
        tokens_estimados_tiktoken=tokens_estimados,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=total_tokens,
        costo_estimado_usd=calcular_costo_usd(
            settings.groq_model, prompt_tokens, completion_tokens),
        latencia_ms=latencia_ms,
    )

    return MatchResponse(resultado=resultado, uso=uso)


async def stream_match(cv_texto: str, oferta_texto: str) -> AsyncGenerator[str, None]:
    messages = build_messages(cv_texto, oferta_texto)
    stream = await _client.chat.completions.create(
        model=settings.groq_model,
        messages=messages,
        temperature=0.2,
        max_completion_tokens=1000,
        stream=True
    )

    async for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta

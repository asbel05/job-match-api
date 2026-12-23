from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class MatchRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    cv_texto: str = Field(min_length=20, max_length=15000)
    oferta_texto: str = Field(min_length=20, max_length=15000)


class MatchResult(BaseModel):
    porcentaje_match: int = Field(ge=0, le=100)
    nivel_recomendacion: Literal[
        "aplicar_ya",
        "aplicar_con_reservas",
        "no_priorizar",
    ]
    fortalezas: list[str]
    brechas: list[str]
    skills_faltantes: list[str]
    resumen: str


class UsageInfo(BaseModel):
    model: str
    tokens_estimados_tiktoken: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    costo_estimado_usd: float
    latencia_ms: int


class MatchResponse(BaseModel):
    resultado: MatchResult
    uso: UsageInfo

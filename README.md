# Job Match API

API REST de práctica construida con **FastAPI**, **Pydantic** y el **SDK oficial de Groq** para comparar un CV contra una oferta de empleo usando Structured Outputs, conteo de tokens (`tiktoken`), estimación de costo y streaming.

## Stack
- Python 3.13 + `uv`
- FastAPI + Pydantic v2
- `groq`
- `tiktoken`
- Structured Outputs

## Cómo ejecutar en local

1. Instalar dependencias:
   ```cmd
   uv sync
   ```
2. Copiar `.env.example` a `.env` y colocar tu API key de Groq:
   ```env
   GROQ_API_KEY=tu_api_key_de_groq
   GROQ_MODEL=openai/gpt-oss-120b
   ```
3. Levantar el servidor:
   ```cmd
   uv run fastapi dev src\job_match_api\main.py
   ```
4. Abrir la documentación interactiva en `http://127.0.0.1:8000/docs`.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/health` | Verifica que la API está activa |
| `POST` | `/analyze` | Evalúa CV vs. oferta (`MatchRequest` → `MatchResponse` con JSON estricto, tokens, latencia y costo estimado) |
| `POST` | `/analyze/stream` | Evalúa CV vs. oferta devolviendo texto libre en streaming (`MatchRequest`) |

## Nota
Proyecto de aprendizaje enfocado en fundamentos de trabajo con LLMs en Python.

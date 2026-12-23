from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from groq import APIError, APITimeoutError
from pydantic import ValidationError

from job_match_api.schemas.match import MatchRequest, MatchResponse
from job_match_api.services.llm_service import analyze_match, stream_match

router = APIRouter(tags=["match"])


@router.post("/analyze", response_model=MatchResponse)
async def analyze(payload: MatchRequest):
    try:
        return await analyze_match(payload.cv_texto, payload.oferta_texto)
    except APITimeoutError:
        raise HTTPException(status_code=504, detail="Timeout al llamar a Groq")
    except APIError as e:
        raise HTTPException(
            status_code=502, detail=f"Error del proveedor Groq: {e}")
    except ValidationError as e:
        raise HTTPException(
            status_code=502, detail=f"El modelo devolvió un JSON inválido: {e}")


@router.post("/analyze/stream")
async def analyze_stream(payload: MatchRequest):
    try:
        generador = stream_match(payload.cv_texto, payload.oferta_texto)
        return StreamingResponse(generador, media_type="text/plain; charset=utf-8")
    except APITimeoutError:
        raise HTTPException(status_code=504, detail="Timeout al llamar a Groq")
    except APIError as e:
        raise HTTPException(
            status_code=502, detail=f"Error del proveedor Groq: {e}")

from fastapi import FastAPI

from job_match_api.routers.match import router as match_router

app = FastAPI(title="Job Match API")
app.include_router(match_router)


@app.get("/health")
def health():
    return {"status": "ok"}

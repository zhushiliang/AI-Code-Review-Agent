"""
AI Code Review Agent - Backend
智能代码审查系统
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from database import init_db
from api import router as api_router
from agents import SecurityReviewer, PerformanceReviewer, QualityReviewer, SummaryReviewer

app = FastAPI(
    title="AI Code Review Agent",
    description="基于多智能体协作的智能代码审查系统",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.on_event("startup")
async def startup():
    init_db()


AVAILABLE_AGENTS = {
    "security": SecurityReviewer(),
    "performance": PerformanceReviewer(),
    "quality": QualityReviewer(),
    "summary": SummaryReviewer(),
}


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/api/agents")
async def list_agents():
    return {
        "agents": [
            {"id": a.agent_id, "name": a.name, "icon": a.icon}
            for a in AVAILABLE_AGENTS.values()
        ]
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

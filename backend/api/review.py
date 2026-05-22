"""Code review API with SSE streaming."""
import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import ReviewRecord
from agents import SecurityReviewer, PerformanceReviewer, QualityReviewer, SummaryReviewer
from engine.workflow import ReviewEngine

router = APIRouter()

agents = {
    "security": SecurityReviewer(),
    "performance": PerformanceReviewer(),
    "quality": QualityReviewer(),
    "summary": SummaryReviewer(),
}
engine = ReviewEngine(agents)


class ReviewRequest(BaseModel):
    code: str
    language: str = "python"
    filename: str = "untitled.py"
    stream: bool = True


@router.post("")
async def review_code(request: ReviewRequest, db: Session = Depends(get_db)):
    record = ReviewRecord(
        filename=request.filename,
        language=request.language,
        code_content=request.code,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    if not request.stream:
        full_summary = ""
        async for event in engine.review(request.code, request.language, request.filename):
            if event["type"] == "done":
                full_summary = event["data"].get("summary", "")
        record.review_result = json.dumps({"summary": full_summary})
        db.commit()
        return {"id": record.id, "summary": full_summary}

    return StreamingResponse(
        _stream_review(record.id, request.code, request.language, request.filename, db),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


async def _stream_review(record_id: int, code: str, language: str, filename: str, db: Session):
    try:
        async for event in engine.review(code, language, filename):
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

            if event["type"] == "done":
                summary = event["data"].get("summary", "")
                record = db.query(ReviewRecord).filter(ReviewRecord.id == record_id).first()
                if record:
                    record.review_result = json.dumps(event["data"])
                    db.commit()

        yield f"data: {json.dumps({'type': 'complete'}, ensure_ascii=False)}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'data': {'message': str(e)}}, ensure_ascii=False)}\n\n"


@router.get("/history")
async def get_history(limit: int = 20, db: Session = Depends(get_db)):
    records = db.query(ReviewRecord).order_by(ReviewRecord.created_at.desc()).limit(limit).all()
    return {"reviews": [{"id": r.id, "filename": r.filename, "language": r.language, "created_at": r.created_at.isoformat()} for r in records]}

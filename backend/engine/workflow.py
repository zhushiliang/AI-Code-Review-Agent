"""Code review workflow engine."""
from typing import AsyncGenerator, Any


class ReviewEngine:
    def __init__(self, agents: dict[str, Any]):
        self.agents = agents

    async def review(self, code: str, language: str, filename: str) -> AsyncGenerator[dict, None]:
        yield {"type": "start", "data": {"filename": filename, "language": language}}

        reviewers = ["security", "performance", "quality"]
        results: dict[str, str] = {}

        for reviewer_id in reviewers:
            agent = self.agents.get(reviewer_id)
            if not agent:
                continue

            yield {"type": "step_start", "data": {"agent_id": reviewer_id, "agent_name": agent.name}}

            try:
                full_result = ""
                async for chunk in agent.run_stream(code, {"language": language, "filename": filename}):
                    full_result += chunk
                    yield {"type": "step_chunk", "data": {"agent_id": reviewer_id, "chunk": chunk}}

                results[reviewer_id] = full_result
                yield {"type": "step_complete", "data": {"agent_id": reviewer_id}}
            except Exception as e:
                yield {"type": "step_error", "data": {"agent_id": reviewer_id, "error": str(e)}}

        yield {"type": "reviewers_done", "data": results}

        summary_agent = self.agents.get("summary")
        if summary_agent:
            yield {"type": "step_start", "data": {"agent_id": "summary", "agent_name": summary_agent.name}}
            try:
                full_summary = ""
                async for chunk in summary_agent.run_stream(code, {"language": language, "filename": filename, "reviews": results}):
                    full_summary += chunk
                    yield {"type": "step_chunk", "data": {"agent_id": "summary", "chunk": chunk}}
                yield {"type": "step_complete", "data": {"agent_id": "summary"}}
                yield {"type": "done", "data": {"summary": full_summary, "details": results}}
            except Exception as e:
                yield {"type": "step_error", "data": {"agent_id": "summary", "error": str(e)}}

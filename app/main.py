"""FastAPI SSE gateway + lightweight web UI for the multi-agent pipeline."""

from __future__ import annotations

import json
import os
import pathlib
import uuid
from collections.abc import AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from shared.authenticated_httpx import create_authenticated_client
from shared.telemetry import configure_telemetry

configure_telemetry("sap-change-impact-app")

app = FastAPI(title="SAP Change-Impact Multi-Agent Advisor", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ORCHESTRATOR_URL = os.environ.get("ORCHESTRATOR_SERVER_URL", "http://localhost:8004").rstrip("/")
STATIC_DIR = pathlib.Path(__file__).parent / "static"


class ChatRequest(BaseModel):
    prompt: str
    user_id: str = "demo-user"
    session_id: str | None = None


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "orchestrator_url": ORCHESTRATOR_URL}


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/fixture")
async def get_fixture() -> dict:
    fixture_path = pathlib.Path(__file__).parent.parent / "fixtures" / "sample_transport_change.json"
    return json.loads(fixture_path.read_text(encoding="utf-8"))


async def _list_apps(base_url: str) -> list[str]:
    client = create_authenticated_client(base_url)
    async with client:
        resp = await client.get(f"{base_url}/list-apps")
        resp.raise_for_status()
        return resp.json()


async def _ensure_session(base_url: str, app_name: str, user_id: str, session_id: str) -> None:
    client = create_authenticated_client(base_url)
    async with client:
        await client.post(
            f"{base_url}/apps/{app_name}/users/{user_id}/sessions/{session_id}",
            json={},
        )


@app.post("/api/chat_stream")
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    try:
        apps = await _list_apps(ORCHESTRATOR_URL)
        app_name = apps[0]
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to reach orchestrator at {ORCHESTRATOR_URL}: {exc}",
        ) from exc

    session_id = req.session_id or str(uuid.uuid4())
    await _ensure_session(ORCHESTRATOR_URL, app_name, req.user_id, session_id)

    payload = {
        "appName": app_name,
        "userId": req.user_id,
        "sessionId": session_id,
        "newMessage": {"role": "user", "parts": [{"text": req.prompt}]},
    }

    async def event_generator() -> AsyncGenerator[str, None]:
        client = create_authenticated_client(ORCHESTRATOR_URL)
        async with (
            client,
            client.stream("POST", f"{ORCHESTRATOR_URL}/run_sse", json=payload) as resp,
        ):
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line:
                    yield f"{line}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

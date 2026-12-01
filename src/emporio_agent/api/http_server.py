"""API HTTP: POST /api/chat (mensagem), GET /api/history/{session_id} e a interface web em /."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from emporio_agent.api.container import PHOTOS_DIR, PROJECT_ROOT, Settings, build_chat_service
from emporio_agent.application.chat_service import MAX_MESSAGE_CHARS, ChatService, InvalidMessageError

WEB_DIST = PROJECT_ROOT / "web" / "dist"


class ChatRequest(BaseModel):
    session_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)


class ChatResponse(BaseModel):
    reply: str
    tools_used: list[str]
    degraded: bool
    cards: list[dict] = Field(default_factory=list)


def create_app(service: ChatService | None = None) -> FastAPI:
    state: dict[str, ChatService] = {}

    @asynccontextmanager
    async def lifespan(_: FastAPI):  # noqa: ANN202 - assinatura exigida pelo FastAPI
        state["chat"] = service or build_chat_service()
        yield
        await state["chat"].close()

    app = FastAPI(title="Empório da Música: atendimento", lifespan=lifespan)

    @app.get("/api/health")
    async def health() -> dict:
        return {"ok": True}

    @app.post("/api/chat", response_model=ChatResponse)
    async def chat(request: ChatRequest) -> ChatResponse:
        try:
            result = await state["chat"].handle(request.session_id, request.message)
        except InvalidMessageError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return ChatResponse(reply=result.reply, tools_used=list(result.tools_used), degraded=result.degraded,
                            cards=list(result.cards))

    @app.get("/api/history/{session_id}")
    async def history(session_id: str) -> dict:
        return {"session_id": session_id, "messages": state["chat"].history(session_id)}

    photos = Settings.from_env().data_dir / PHOTOS_DIR
    if photos.is_dir():
        app.mount("/media/products", StaticFiles(directory=photos), name="product-photos")

    if WEB_DIST.is_dir():
        app.mount("/assets", StaticFiles(directory=WEB_DIST / "assets"), name="assets")

        @app.get("/")
        async def index() -> FileResponse:
            return FileResponse(Path(WEB_DIST / "index.html"))

    return app


def main() -> None:
    uvicorn.run(create_app(), host=os.getenv("EMPORIO_HOST", "127.0.0.1"), port=int(os.getenv("EMPORIO_PORT", "8000")))


if __name__ == "__main__":
    main()

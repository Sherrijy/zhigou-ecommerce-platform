import asyncio
import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from utils.auth import get_current_user

router = APIRouter(prefix="/api/ai", tags=["AI客服"])

_conversation_manager = None
_graph = None


def set_instances(conversation_manager, graph):
    global _conversation_manager, _graph
    _conversation_manager = conversation_manager
    _graph = graph


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = Field(default=None)
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    answer: str
    conversation_id: str
    route: Optional[str] = None
    stages: Optional[List[dict]] = None


class ConversationResponse(BaseModel):
    conversation_id: str
    user_id: str
    title: Optional[str] = None
    status: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class MessageResponse(BaseModel):
    id: int
    conversation_id: str
    role: str
    content: str
    turn_number: int
    metadata: Optional[dict] = None
    created_at: Optional[str] = None


def _ensure_conversation(conversation_id: Optional[str], user_id: int) -> str:
    if conversation_id:
        if not _conversation_manager.verify_owner(conversation_id, user_id):
            raise HTTPException(status_code=403, detail="无权访问该会话")
        return conversation_id
    return _conversation_manager.create(str(user_id))


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(user: dict = Depends(get_current_user)):
    cid = _conversation_manager.create(str(user["user_id"]))
    conv = _conversation_manager.get_conversation(cid)
    return ConversationResponse(**conv)


@router.get("/conversations", response_model=List[ConversationResponse])
async def list_conversations(user: dict = Depends(get_current_user)):
    convs = _conversation_manager.list_conversations(str(user["user_id"]))
    return [ConversationResponse(**c) for c in convs]


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(conversation_id: str, user: dict = Depends(get_current_user)):
    if not _conversation_manager.verify_owner(conversation_id, user["user_id"]):
        raise HTTPException(status_code=403, detail="无权访问该会话")
    conv = _conversation_manager.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="会话不存在")
    return ConversationResponse(**conv)


@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_messages(conversation_id: str, user: dict = Depends(get_current_user)):
    if not _conversation_manager.verify_owner(conversation_id, user["user_id"]):
        raise HTTPException(status_code=403, detail="无权访问该会话")
    messages = _conversation_manager.get_history(conversation_id)
    return [MessageResponse(**m) for m in messages]


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str, user: dict = Depends(get_current_user)):
    if not _conversation_manager.verify_owner(conversation_id, user["user_id"]):
        raise HTTPException(status_code=403, detail="无权访问该会话")
    if not _conversation_manager.delete(conversation_id):
        raise HTTPException(status_code=404, detail="会话不存在")
    return {"success": True}


@router.post("/chat", response_model=ChatResponse)
async def chat(body: ChatRequest, user: dict = Depends(get_current_user)):
    cid = _ensure_conversation(body.conversation_id, user["user_id"])
    result = _graph.run(body.message.strip(), cid, user["user_id"])
    return ChatResponse(
        answer=result["content"],
        conversation_id=cid,
        route=result.get("route"),
        stages=result.get("stages"),
    )


@router.post("/chat/stream")
async def chat_stream(body: ChatRequest, user: dict = Depends(get_current_user)):
    cid = _ensure_conversation(body.conversation_id, user["user_id"])
    message = body.message.strip()
    loop = asyncio.get_event_loop()
    queue: asyncio.Queue = asyncio.Queue()

    def on_stage(s: dict):
        loop.call_soon_threadsafe(queue.put_nowait, ("stage", s))

    def on_token(text: str):
        loop.call_soon_threadsafe(queue.put_nowait, ("token", text))

    async def run_graph():
        try:
            result = await asyncio.to_thread(
                _graph.run_with_stream,
                message,
                cid,
                user["user_id"],
                on_stage,
                on_token,
            )
            await queue.put(("done", result))
        except Exception as e:
            await queue.put(("error", str(e)))

    async def event_generator():
        task = asyncio.create_task(run_graph())
        summarizing_sent = False
        try:
            while True:
                kind, payload = await queue.get()
                if kind == "stage":
                    yield f"event: stage\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"
                    if payload.get("stage") == "summarizing" and not summarizing_sent:
                        summarizing_sent = True
                elif kind == "token":
                    yield f"event: token\ndata: {json.dumps({'text': payload}, ensure_ascii=False)}\n\n"
                elif kind == "done":
                    result = payload
                    yield f"event: done\ndata: {json.dumps({'conversation_id': cid, 'route': result.get('route')}, ensure_ascii=False)}\n\n"
                    break
                elif kind == "error":
                    yield f"event: error\ndata: {json.dumps({'message': payload}, ensure_ascii=False)}\n\n"
                    break
        finally:
            await task

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

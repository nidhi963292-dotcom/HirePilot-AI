from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.conversation import Conversation
from app.schemas.agent import ChatRequest, ChatResponse
from app.services.agent_service import AgentService
from app.utils.security import get_current_user

router = APIRouter(tags=["agent"])
agent_service = AgentService()


@router.post("/agent/chat", response_model=ChatResponse)
async def chat_with_agent(
    payload: ChatRequest,
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """
    Interactive chat with the HirePilot AI career assistant.
    The agent dynamically decides which backend tools to invoke (search, rank, save, gap).
    """
    # Retrieve past conversation turns
    result = await db.execute(
        select(Conversation).where(Conversation.user_id == current_user.id)
    )
    conv = result.scalar_one_or_none()
    history = conv.messages if conv and conv.messages else []

    agent_output = await agent_service.process_message(
        user_id=str(current_user.id),
        message=payload.message,
        conversation_history=history,
        db=db,
    )

    return {
        "response": agent_output.get("response", ""),
        "conversation_id": str(conv.id) if conv else None,
        "tool_logs": agent_output.get("tool_logs", []),
    }


@router.get("/agent/history")
@router.get("/agent/conversations/{conversation_id}")
async def get_chat_history(
    conversation_id: str | None = None,
    current_user: Any = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get message history for the user's career assistant conversation."""
    result = await db.execute(
        select(Conversation).where(Conversation.user_id == current_user.id)
    )
    conv = result.scalar_one_or_none()

    messages = conv.messages if conv and conv.messages else []
    return {
        "messages": messages,
        "conversation_id": str(conv.id) if conv else None,
    }

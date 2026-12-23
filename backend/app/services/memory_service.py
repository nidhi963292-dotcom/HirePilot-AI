"""
Memory Service
Manages short-term and long-term conversational memory for the AI agent.
"""

import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

MAX_CONVERSATION_MESSAGES = 50
SHORT_TERM_WINDOW = 10


class MemoryService:
    async def get_short_term_memory(self, user_id: str, db: AsyncSession) -> dict:
        """Return recent conversation (last N messages) and recent activity."""
        from app.models.conversation import Conversation
        from app.models.saved_job import SavedJob

        result = await db.execute(
            select(Conversation).where(Conversation.user_id == user_id)
        )
        conv = result.scalar_one_or_none()

        recent_messages = []
        if conv and conv.messages:
            msgs = conv.messages if isinstance(conv.messages, list) else []
            recent_messages = msgs[-SHORT_TERM_WINDOW:]

        # Recent saved jobs
        saved_result = await db.execute(
            select(SavedJob).where(SavedJob.user_id == user_id).order_by(SavedJob.saved_at.desc()).limit(5)
        )
        saved_jobs = saved_result.scalars().all()
        recent_saved = [{"job_id": str(sj.job_id), "status": sj.status} for sj in saved_jobs]

        return {
            "recent_messages": recent_messages,
            "recent_saved_jobs": recent_saved,
        }

    async def get_long_term_memory(self, user_id: str, db: AsyncSession) -> dict:
        """Return preferences, saved jobs count, and candidate profile summary."""
        from app.models.preferences import UserPreferences
        from app.models.candidate import CandidateProfile
        from app.models.saved_job import SavedJob
        from sqlalchemy import func

        # Preferences
        pref_result = await db.execute(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        prefs = pref_result.scalar_one_or_none()
        prefs_dict = {}
        if prefs:
            prefs_dict = {
                "preferred_location": prefs.preferred_location,
                "job_type": prefs.job_type,
                "desired_roles": prefs.desired_roles or [],
                "career_interests": prefs.career_interests or [],
            }

        # Candidate profile summary
        cand_result = await db.execute(
            select(CandidateProfile).where(CandidateProfile.user_id == user_id)
        )
        profile = cand_result.scalar_one_or_none()
        profile_summary = {}
        if profile:
            skills = profile.skills or []
            profile_summary = {
                "top_skills": skills[:10] if isinstance(skills, list) else [],
                "preferred_role": profile.preferred_role,
                "location": profile.location,
                "summary": (profile.summary or "")[:200],
            }

        # Saved jobs count
        count_result = await db.execute(
            select(func.count()).select_from(SavedJob).where(SavedJob.user_id == user_id)
        )
        saved_count = count_result.scalar() or 0

        return {
            "preferences": prefs_dict,
            "profile_summary": profile_summary,
            "saved_jobs_count": saved_count,
        }

    async def save_conversation_turn(
        self,
        user_id: str,
        role: str,
        content: str,
        tool_calls: Optional[list],
        db: AsyncSession,
    ):
        """Append a message to the conversation history. Keep last MAX messages."""
        from app.models.conversation import Conversation

        result = await db.execute(
            select(Conversation).where(Conversation.user_id == user_id)
        )
        conv = result.scalar_one_or_none()

        new_message = {"role": role, "content": content}
        if tool_calls:
            new_message["tool_calls"] = tool_calls

        if conv is None:
            conv = Conversation(user_id=user_id, messages=[new_message])
            db.add(conv)
        else:
            msgs: list = list(conv.messages or [])
            msgs.append(new_message)
            # Trim to max window
            if len(msgs) > MAX_CONVERSATION_MESSAGES:
                msgs = msgs[-MAX_CONVERSATION_MESSAGES:]
            conv.messages = msgs

        await db.commit()
        logger.debug(f"Saved conversation turn for user {user_id}: role={role}")

    async def get_relevant_context(self, user_id: str, query: str, db: AsyncSession) -> str:
        """Build a context string for the agent: profile summary + preferences + recent activity."""
        try:
            long_term = await self.get_long_term_memory(user_id, db)
            short_term = await self.get_short_term_memory(user_id, db)
        except Exception as e:
            logger.warning(f"Could not load memory for user {user_id}: {e}")
            return ""

        parts = []

        profile = long_term.get("profile_summary", {})
        if profile:
            parts.append(
                f"Candidate Profile:\n"
                f"- Preferred Role: {profile.get('preferred_role', 'N/A')}\n"
                f"- Location: {profile.get('location', 'N/A')}\n"
                f"- Top Skills: {', '.join(profile.get('top_skills', []))}\n"
                f"- Summary: {profile.get('summary', 'N/A')}"
            )

        prefs = long_term.get("preferences", {})
        if prefs:
            parts.append(
                f"Preferences:\n"
                f"- Job Type: {prefs.get('job_type', 'N/A')}\n"
                f"- Location: {prefs.get('preferred_location', 'N/A')}\n"
                f"- Desired Roles: {', '.join(prefs.get('desired_roles', []))}"
            )

        saved_count = long_term.get("saved_jobs_count", 0)
        if saved_count:
            parts.append(f"Activity: {saved_count} jobs saved so far.")

        return "\n\n".join(parts)

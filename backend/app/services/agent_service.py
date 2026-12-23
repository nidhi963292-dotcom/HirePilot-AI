"""
Agent Service
AI agent orchestrator with tool calling via Gemini function declarations.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Optional

from google import genai
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

MAX_TOOL_ROUNDS = 5

AGENT_SYSTEM_PROMPT = """You are HirePilot, an expert AI career assistant. Your job is to help candidates:
- Find relevant job opportunities matching their skills and preferences
- Understand their skill gaps and how to close them
- Save interesting jobs for later review
- Manage their job search preferences
- Get personalized job recommendations

You have access to tools to search jobs, view the candidate profile, rank results, save jobs, update preferences, and analyze skill gaps.

Guidelines:
- Always be helpful, encouraging, and specific
- Use tools to get real data before giving advice
- When searching for jobs, use the candidate's actual profile data
- Explain your findings clearly with specific details
- Never fabricate job listings or candidate data
- If a tool call fails, let the user know and suggest alternatives"""

TOOL_DEFINITIONS = [
    {
        "name": "search_jobs",
        "description": "Search for jobs matching a query. Use for finding jobs by role, skills, or location.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Natural language search query"},
                "location": {"type": "string", "description": "Location filter, optional"},
                "job_type": {
                    "type": "string",
                    "description": "Employment type: full-time, internship, remote, part-time",
                },
                "limit": {"type": "integer", "description": "Max results to return, default 10"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_candidate_profile",
        "description": "Retrieve the current candidate's profile including skills, experience, and education.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "rank_jobs",
        "description": "Rank a list of jobs by compatibility with the candidate profile.",
        "parameters": {
            "type": "object",
            "properties": {
                "job_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of job IDs to rank",
                },
            },
            "required": ["job_ids"],
        },
    },
    {
        "name": "save_job",
        "description": "Save a job to the candidate's saved jobs list.",
        "parameters": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "description": "ID of the job to save"},
                "notes": {"type": "string", "description": "Optional notes about why to save this job"},
            },
            "required": ["job_id"],
        },
    },
    {
        "name": "update_preferences",
        "description": "Update the candidate's job search preferences.",
        "parameters": {
            "type": "object",
            "properties": {
                "preferred_location": {"type": "string", "description": "Preferred work location"},
                "job_type": {"type": "string", "description": "Preferred job type"},
                "desired_roles": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of desired job roles",
                },
            },
            "required": [],
        },
    },
    {
        "name": "analyze_skill_gap",
        "description": "Analyze the skill gap between the candidate and a specific job.",
        "parameters": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "description": "ID of the job to analyze against"},
            },
            "required": ["job_id"],
        },
    },
]

# Tool name → handler import path
TOOL_REGISTRY = {
    "search_jobs": "app.tools.search_jobs.run_search_jobs",
    "get_candidate_profile": "app.tools.get_candidate_profile.run_get_candidate_profile",
    "rank_jobs": "app.tools.rank_jobs.run_rank_jobs",
    "save_job": "app.tools.save_job.run_save_job",
    "update_preferences": "app.tools.update_preferences.run_update_preferences",
    "analyze_skill_gap": "app.tools.analyze_skill_gap.run_analyze_skill_gap",
}


async def _import_and_call(tool_name: str, args: dict, user_id: str, db: AsyncSession) -> dict:
    """Dynamically import and call a tool handler."""
    import importlib

    module_path, func_name = TOOL_REGISTRY[tool_name].rsplit(".", 1)
    try:
        module = importlib.import_module(module_path)
        func = getattr(module, func_name)
        return await func(args=args, user_id=user_id, db=db)
    except Exception as e:
        logger.error(f"Tool {tool_name} raised an error: {e}")
        return {"success": False, "error": str(e)}


class AgentService:
    def __init__(self):
        from app.config import settings

        self.client = (
            genai.Client(api_key=settings.GEMINI_API_KEY, http_options={"timeout": 20000})
            if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip()
            else None
        )
        self.model = settings.GEMINI_MODEL
        self.memory = None  # Lazy import to avoid circular deps

    def _get_memory(self):
        if self.memory is None:
            from app.services.memory_service import MemoryService
            self.memory = MemoryService()
        return self.memory

    async def process_message(
        self,
        user_id: str,
        message: str,
        conversation_history: list[dict],
        db: AsyncSession,
    ) -> dict:
        """
        Main agent loop:
        1. Build context from memory
        2. Call Gemini with function declarations
        3. Execute tool calls if present
        4. Continue conversation with tool results
        5. Return final response + tool_logs
        """
        if not self.client:
            return {
                "response": "The AI Career Assistant requires a Gemini API key. Please configure `GEMINI_API_KEY` in `backend/.env` to enable dynamic agent reasoning. In the meantime, you can explore Semantic Search, Job Recommendations, and the Skill Gap Analyzer directly from your dashboard!",
                "tool_logs": [],
                "agent_metadata": {"model": "fallback", "rounds": 0},
            }
        memory = self._get_memory()

        # Build context
        context = await memory.get_relevant_context(user_id, message, db)
        system_with_context = AGENT_SYSTEM_PROMPT
        if context:
            system_with_context += f"\n\n## Current Candidate Context\n{context}"

        # Build input from history + current message
        history_text = ""
        for turn in conversation_history[-8:]:  # Last 8 turns
            role = turn.get("role", "user")
            content = turn.get("content", "")
            history_text += f"{role.upper()}: {content}\n"

        full_input = history_text + f"USER: {message}" if history_text else message

        tool_logs = []
        final_response = ""

        # Agentic loop
        import asyncio

        loop = asyncio.get_event_loop()
        current_input = full_input

        for round_num in range(MAX_TOOL_ROUNDS):
            logger.info(f"Agent round {round_num + 1}/{MAX_TOOL_ROUNDS} for user {user_id}")

            try:
                interaction = await loop.run_in_executor(
                    None,
                    lambda inp=current_input: self.client.interactions.create(
                        model=self.model,
                        input=inp,
                        system_instruction=system_with_context,
                        tools=[{"type": "function", **td} for td in TOOL_DEFINITIONS],
                        store=False,
                    ),
                )
            except Exception as e:
                logger.error(f"Agent LLM call failed on round {round_num + 1}: {e}")
                final_response = "I encountered an error while processing your request. Please try again."
                break

            # Check for function calls in steps
            has_tool_calls = False
            tool_results_text = ""

            steps = getattr(interaction, "steps", []) or []
            for step in steps:
                step_type = getattr(step, "type", None) or getattr(step, "step_type", None)
                if step_type in ("function_call", "tool_call"):
                    has_tool_calls = True
                    fn_name = getattr(step, "name", None) or getattr(step, "function_call", {}).get("name")
                    fn_args_raw = getattr(step, "args", None) or getattr(step, "function_call", {}).get("args", {})

                    if isinstance(fn_args_raw, str):
                        try:
                            fn_args = json.loads(fn_args_raw)
                        except Exception:
                            fn_args = {}
                    else:
                        fn_args = fn_args_raw or {}

                    ts = datetime.now(timezone.utc).isoformat()
                    logger.info(f"Executing tool: {fn_name} with args: {fn_args}")

                    if fn_name in TOOL_REGISTRY:
                        result = await _import_and_call(fn_name, fn_args, user_id, db)
                    else:
                        result = {"success": False, "error": f"Unknown tool: {fn_name}"}

                    tool_logs.append({
                        "timestamp": ts,
                        "tool": fn_name,
                        "args": fn_args,
                        "result": result,
                        "success": result.get("success", False),
                    })

                    tool_results_text += (
                        f"\nTOOL RESULT ({fn_name}): {json.dumps(result, default=str)}\n"
                    )

            # If no tool calls, we have a final answer
            if not has_tool_calls:
                final_response = (
                    getattr(interaction, "output_text", None)
                    or getattr(interaction, "output", None)
                    or ""
                )
                break

            # Continue with tool results injected
            current_input = full_input + tool_results_text
        else:
            # Exhausted tool rounds — get a final answer without tools
            try:
                final_interaction = await loop.run_in_executor(
                    None,
                    lambda: self.client.interactions.create(
                        model=self.model,
                        input=current_input + "\nPlease provide your final answer to the user.",
                        system_instruction=system_with_context,
                        store=False,
                    ),
                )
                final_response = (
                    getattr(final_interaction, "output_text", None)
                    or getattr(final_interaction, "output", None)
                    or ""
                )
            except Exception as e:
                logger.error(f"Final agent response failed: {e}")
                final_response = "I've gathered the information you need. Please let me know if you have any follow-up questions."

        # Persist to conversation memory
        try:
            await memory.save_conversation_turn(user_id, "user", message, None, db)
            await memory.save_conversation_turn(
                user_id, "assistant", final_response,
                [{"tool": tl["tool"], "success": tl["success"]} for tl in tool_logs] if tool_logs else None,
                db,
            )
        except Exception as e:
            logger.warning(f"Could not persist conversation: {e}")

        return {
            "response": final_response,
            "tool_logs": tool_logs,
        }

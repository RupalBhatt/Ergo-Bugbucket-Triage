import os
from functools import lru_cache

from strands import Agent
from strands.agent.conversation_manager.null_conversation_manager import NullConversationManager
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from model.load import load_model
from parse import parse_payload
from memory.session import get_memory_session_manager
from triage_tools import TRIAGE_TOOLS

SYSTEM_PROMPT = """You are a bug-triage assistant for a Python codebase.
Given a bug report:
1. Use the tools to find the code most likely responsible. Read before concluding.
2. Respond with ONLY a JSON object with keys:
   component (string), severity ("low"|"medium"|"high"|"critical"),
   suspected_cause (string, cite file:line), next_step (string).
Do not modify anything. If you cannot find the cause, say so in suspected_cause."""

SYSTEM_PROMPT_RUBRIC = SYSTEM_PROMPT + """

Severity rubric (apply it literally):
- critical: security hole, data loss or corruption, or money calculated wrongly.
- high: wrong results or crashes in a core feature for many users, or failures
  that happen in normal production use.
- medium: a feature misbehaves but has a workaround or affects few users.
- low: cosmetic or minor."""

# Set TRIAGE_RUBRIC=1 in the Runtime environment to use the rubric prompt.
ACTIVE_PROMPT = SYSTEM_PROMPT_RUBRIC if os.environ.get("TRIAGE_RUBRIC") == "1" else SYSTEM_PROMPT


def _make_conversation_manager():
    return NullConversationManager()


@lru_cache(maxsize=128)
def _get_agent(session_id: str, actor_id: str) -> Agent:
    """Given a session_id and actor_id, return or construct the corresponding Strands agent.
    Agents keep conversation history, so use a NEW session_id for each bug report
    when benchmarking, or one report's context leaks into the next."""
    return Agent(
        model=load_model(),
        session_manager=get_memory_session_manager(session_id, actor_id),
        conversation_manager=_make_conversation_manager(),
        system_prompt=ACTIVE_PROMPT,
        tools=TRIAGE_TOOLS,
    )

def create_app():
    app = BedrockAgentCoreApp()
    log = app.logger

    @app.entrypoint
    async def invoke(payload, context):
        log.info("Invoking Agent.....")

        session_id = getattr(context, "session_id", None) or "default-session"
        prompt, actor_id = parse_payload(payload)

        log.info(f"Invoking with session_id={session_id} and actor_id={actor_id}")
        agent = _get_agent(session_id, actor_id)

        async for event in agent.stream_async(prompt):
            if not isinstance(event, dict) or "event" not in event:
                continue
            cbs = event["event"].get("contentBlockStart")
            if cbs is not None and not cbs.get("start"):
                continue
            yield event

    return app

app = create_app()
if __name__ == "__main__":
    app.run()

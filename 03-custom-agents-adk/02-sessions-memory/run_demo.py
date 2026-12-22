"""Scripted two-session demo proving state + memory survive a new session.

Session 1: user states preferences; the agent saves them to ``user:`` state.
Then the finished session is written to the memory service.
Session 2: a brand-new session for the same user. Preferences are still in
state, and PreloadMemoryTool can surface session 1 from memory.

Needs a Gemini API key:  export GOOGLE_API_KEY=...
"""

import asyncio
import os
import sys

from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent import root_agent

APP_NAME = "sessions_memory_poc"
USER_ID = "ujjwal"


async def ask(runner: Runner, session_id: str, text: str) -> str:
    message = types.Content(role="user", parts=[types.Part(text=text)])
    reply = ""
    async for event in runner.run_async(
        user_id=USER_ID, session_id=session_id, new_message=message
    ):
        if event.is_final_response() and event.content and event.content.parts:
            reply = "".join(part.text or "" for part in event.content.parts)
    return reply


async def main() -> None:
    if not os.environ.get("GOOGLE_API_KEY"):
        sys.exit("Set GOOGLE_API_KEY first (or use Google Skills credits later).")

    session_service = InMemorySessionService()
    memory_service = InMemoryMemoryService()
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
        memory_service=memory_service,
    )

    first = await session_service.create_session(app_name=APP_NAME, user_id=USER_ID)
    print("Session 1:", await ask(
        runner, first.id,
        "Remember: I prefer Azure examples, brief answers, and costs in INR.",
    ))

    finished = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=first.id
    )
    await memory_service.add_session_to_memory(finished)
    print("Session 1 saved to memory. State:", finished.state)

    second = await session_service.create_session(app_name=APP_NAME, user_id=USER_ID)
    print("Session 2:", await ask(
        runner, second.id,
        "What do you remember about how I like answers? Give a one-line example.",
    ))


if __name__ == "__main__":
    asyncio.run(main())

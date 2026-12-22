import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from preferences import forget_preference, recall_preferences, remember_preference


def test_remember_uses_user_prefix():
    state = {}
    result = remember_preference(state, "preferred_cloud", "Azure")
    assert result == {"status": "saved", "key": "preferred_cloud", "value": "azure"}
    assert state == {"user:preferred_cloud": "azure"}


def test_unknown_preference_rejected():
    state = {}
    assert remember_preference(state, "home_address", "pune")["status"] == "rejected"
    assert state == {}


def test_invalid_value_rejected():
    state = {}
    assert remember_preference(state, "answer_style", "poetic")["status"] == "rejected"
    assert state == {}


def test_recall_returns_only_user_preferences():
    state = {
        "user:answer_style": "brief",
        "app:region": "asia-south1",
        "temp:scratch": "x",
        "session_only": 1,
    }
    assert recall_preferences(state) == {"answer_style": "brief"}


def test_forget_removes_from_recall():
    state = {"user:cost_currency": "inr"}
    assert forget_preference(state, "cost_currency")["status"] == "forgotten"
    assert recall_preferences(state) == {}


def test_forget_missing_preference():
    assert forget_preference({}, "answer_style")["status"] == "not_found"


def test_user_state_survives_new_session():
    """The core claim of this POC, proven without a model.

    InMemorySessionService keeps ``user:`` state per user, so a second
    session for the same user starts with the preferences already present,
    while a different user does not see them.
    """
    from google.adk.sessions import InMemorySessionService

    async def scenario():
        service = InMemorySessionService()
        first = await service.create_session(app_name="poc", user_id="ujjwal")
        remember_preference(first.state, "preferred_cloud", "azure")
        await service.append_event(
            first,
            _state_delta_event({"user:preferred_cloud": "azure"}),
        )
        second = await service.create_session(app_name="poc", user_id="ujjwal")
        other = await service.create_session(app_name="poc", user_id="someone_else")
        return second.state, other.state

    second_state, other_state = asyncio.run(scenario())
    assert recall_preferences(second_state) == {"preferred_cloud": "azure"}
    assert recall_preferences(other_state) == {}


def _state_delta_event(delta):
    from google.adk.events import Event, EventActions

    return Event(author="test", actions=EventActions(state_delta=delta))

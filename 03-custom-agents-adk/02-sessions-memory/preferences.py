"""Preference logic for the sessions + memory POC.

Kept framework-free so it can be unit-tested without a model or API key.
The ADK tools in agent.py are thin wrappers around these functions.

State prefixes (ADK convention):
- ``user:``  survives across sessions for the same user
- ``app:``   shared across all users of the app
- ``temp:``  lives only for the current invocation, never persisted
- no prefix  lives in the current session only
"""

ALLOWED_PREFERENCES = {
    "preferred_cloud": {"azure", "gcp", "aws"},
    "answer_style": {"brief", "detailed"},
    "cost_currency": {"inr", "usd"},
}


def remember_preference(state: dict, key: str, value: str) -> dict:
    """Store a user preference in session state under the ``user:`` prefix."""
    key = key.strip().lower()
    value = value.strip().lower()
    if key not in ALLOWED_PREFERENCES:
        return {
            "status": "rejected",
            "reason": f"Unknown preference '{key}'. Allowed: {sorted(ALLOWED_PREFERENCES)}",
        }
    if value not in ALLOWED_PREFERENCES[key]:
        return {
            "status": "rejected",
            "reason": f"'{value}' is not valid for {key}. Allowed: {sorted(ALLOWED_PREFERENCES[key])}",
        }
    state[f"user:{key}"] = value
    return {"status": "saved", "key": key, "value": value}


def recall_preferences(state: dict) -> dict:
    """Return only the persisted user preferences from session state."""
    return {
        key.removeprefix("user:"): value
        for key, value in state.items()
        if key.startswith("user:") and value is not None
    }


def forget_preference(state: dict, key: str) -> dict:
    """Remove one user preference. Deleting is a state write of None in ADK."""
    key = key.strip().lower()
    if f"user:{key}" not in state:
        return {"status": "not_found", "key": key}
    state[f"user:{key}"] = None
    return {"status": "forgotten", "key": key}

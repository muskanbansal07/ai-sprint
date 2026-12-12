"""In-memory chat history, one list per session"""
from google.genai import types
from chatbot import make_model_message, make_user_message

MAX_TURNS = 10


class SessionStore:
    """Keeps every session's chat history in a dict, in this process's memory."""

    def __init__(self, max_turns: int = MAX_TURNS) -> None:
        if max_turns < 1:
            raise ValueError("max_turns must at least be 1.")
        self._sessions: dict[str, list[types.Content]] = {}
        self.max_turns = max_turns

    def get(self, session_id: str) -> list[types.Content]:
        """Get session history's copy"""
        history = list(self._sessions.get(session_id, []))
        return history

    def add_exchange(self, session_id: str, user_text: str, model_text: str) -> None:
        """Store the user's message, the model's reply then trim."""
        self._sessions.setdefault(session_id, []).append(make_user_message(user_text))
        self._sessions.setdefault(session_id, []).append(make_model_message(model_text))

        self._sessions[session_id] = self._sessions[session_id][-(self.max_turns * 2):]

    def reset(self, session_id: str) -> bool:
        """Clear session history"""
        popped = self._sessions.pop(session_id, None)
        return popped is not None
            

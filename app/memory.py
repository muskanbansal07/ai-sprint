"""In-memory chat history, one list per session"""
from google.genai import types
from chatbot import make_model_message, make_user_message

MAX_TURNS = 10

class SessionStore:
    """Keeps every session's chat history in a dict, in this process's memory."""

    def __init__(self, max_turns: int = MAX_TURNS) -> None:
        self._sessions: dict[str, list[types.Content]] = {}
        self.max_turns = max_turns

    def get(self, session_id: str) -> list[types.Content]:
        history = list(self._sessions.get(session_id, []))
        return history

    def add_exchange(self, session_id: str, user_text: str, model_text: str) -> None:
        # Work on a copy, and only commit to the real history once the whole exchange succeeds.
        self._sessions.setdefault(session_id, []).append(make_user_message(user_text))
        self._sessions.setdefault(session_id, []).append(make_model_message(model_text))

        self._sessions[session_id] = self._sessions[session_id][-(self.max_turns * 2):]

    def reset(self, session_id: str) -> bool:
        popped = self._sessions.pop(session_id, None)
        return popped is not None
            

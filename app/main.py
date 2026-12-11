"""chatbot as a web API"""
from functools import lru_cache

from google import genai

from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException

from app.models import ChatRequest, ChatResponse
from app.memory import SessionStore
from app.config import Settings, get_settings

app = FastAPI()

@lru_cache
def get_store() -> SessionStore:
    return SessionStore()

@lru_cache
def get_client(settings: Settings = Depends(get_settings)) -> genai.Client:
    return genai.Client(api_key=settings.gemini_api_key.get_secret_value())


@app.get("/")
def root():
    """Simple welcome message to confirm the API is reachable."""
    return {"message": "Hi, API reachable!"}


@app.get("/health")
def health():
    """Tell the caller the app is alive"""
    return {"status": "ok"}

@app.post("/chat")
def chat(req: ChatRequest, store: SessionStore = Depends(get_store)) -> ChatResponse:
    """Reply to the user's chat message (echo for now)"""

    history = store.get(session_id=req.session_id)

    reply="You said: " + req.message + " Messages in History: " + str(len(history))

    store.add_exchange(session_id=req.session_id, user_text=req.message, model_text=reply)

    return ChatResponse(
        reply=reply,
        session_id=req.session_id)


@app.delete("/chat/{session_id}")
def reset_chat(session_id: str, store: SessionStore = Depends(get_store)):
    value = store.reset(session_id=session_id)
    if value:
        return {"status": "ok"}
    raise HTTPException(404, "No session associated with this session id")

"""chatbot as a web API"""
from functools import lru_cache

from google import genai
from google.genai import types

from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException

from app.models import ChatRequest, ChatResponse
from app.memory import SessionStore
from app.config import Settings, get_settings
from chatbot import SYSTEM_PROMPT, TEMPERATURE, make_user_message, make_model_message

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
async def chat(
    req: ChatRequest, 
    store: SessionStore = Depends(get_store),
    client: genai.Client = Depends(get_client),
    settings: Settings = Depends(get_settings)
    ) -> ChatResponse:
    """Send the user's message plus this session's history to Gemini."""

    history = store.get(session_id=req.session_id)
    history.append(make_user_message(req.message))

    response = await client.aio.models.generate_content(
        model=settings.gemini_model,
        contents=history,
        config=types.GenerateContentConfig(
            temperature=TEMPERATURE,
            system_instruction=SYSTEM_PROMPT
        ))
    
    reply = response.text
    if reply is None:
        raise HTTPException(502, "AI returned no answer. Please try rephrasing.")

    store.add_exchange(session_id=req.session_id, user_text=req.message, model_text=reply)

    return ChatResponse(
        reply=reply, 
        session_id=req.session_id
    )



@app.delete("/chat/{session_id}")
def reset_chat(session_id: str, store: SessionStore = Depends(get_store)):
    value = store.reset(session_id=session_id)
    if value:
        return {"status": "ok"}
    raise HTTPException(404, "No session associated with this session id")

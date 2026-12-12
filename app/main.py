"""chatbot as a web API"""
import asyncio
import logging
from functools import lru_cache

from google import genai
from google.genai import types, errors

from fastapi import FastAPI, Depends, HTTPException

from app.models import ChatRequest, ChatResponse
from app.memory import SessionStore
from app.config import Settings, get_settings
from chatbot import SYSTEM_PROMPT, TEMPERATURE, make_user_message

app = FastAPI()
logger = logging.getLogger(__name__)
GEMINI_TIMEOUT_SECONDS = 30


@lru_cache
def get_store() -> SessionStore:
    """Create a Global Session Store that can be implemented using Depends."""
    return SessionStore()


@lru_cache
def get_client(settings: Settings = Depends(get_settings)) -> genai.Client:
    """Create the Gemini client once and resuse for every request. """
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

    try: 
        response = await asyncio.wait_for(
            client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=history,
                config=types.GenerateContentConfig(
                    temperature=TEMPERATURE,
                    system_instruction=SYSTEM_PROMPT
            )), timeout=GEMINI_TIMEOUT_SECONDS)
    except TimeoutError:
        logger.warning("Gemini call timed out after %s s", GEMINI_TIMEOUT_SECONDS)
        raise HTTPException(504, "The AI Service took too long.")
    except errors.ClientError as e:
        logger.error("Gemini Client Error: %s", e)
        if e.code == 429:
            raise HTTPException(503, "The AI Service is busy. Please try again in a minute.")
        raise HTTPException(500, "Server misconfigured")
    except errors.ServerError as e:
        logger.error("AI Service Unavailable: %s", e)
        raise HTTPException(502, "AI Service Unavailable")
        
    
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
    """Delete a session's history. 404 if it never existed."""
    existed = store.reset(session_id=session_id)
    if existed:
        return {"status": "reset"}
    raise HTTPException(404, "No session associated with this session id")



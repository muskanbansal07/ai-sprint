"""chatbot as a web API"""
from fastapi import FastAPI
from fastapi import HTTPException
from app.models import ChatRequest, ChatResponse
from app.memory import SessionStore

app = FastAPI()
store = SessionStore()


@app.get("/")
def root():
    """Simple welcome message to confirm the API is reachable."""
    return {"message": "Hi, API reachable!"}


@app.get("/health")
def health():
    """Tell the caller the app is alive"""
    return {"status": "ok"}

@app.post("/chat")
def chat(req: ChatRequest) -> ChatResponse:
    """Reply to the user's chat message (echo for now)"""

    history = store.get(session_id=req.session_id)

    reply="You said: " + req.message + " Messages in History: " + str(len(history))

    store.add_exchange(session_id=req.session_id, user_text=req.message, model_text=reply)

    return ChatResponse(
        reply=reply,
        session_id=req.session_id)


@app.delete("/chat/{session_id}")
def reset_chat(session_id: str):
    value = store.reset(session_id=session_id)
    if value:
        return {"status": "ok"}
    raise HTTPException(404, "No session associated with this session id")

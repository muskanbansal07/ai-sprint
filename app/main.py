"""chatbot as a web API"""
from fastapi import FastAPI
from app.models import ChatRequest, ChatResponse

app = FastAPI()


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
    """Repl to the user's chat message (echo for now)"""
    return ChatResponse(reply="You said: " + req.message,
                        session_id=req.session_id)

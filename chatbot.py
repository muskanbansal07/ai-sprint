import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors


SYSTEM_PROMPT = "You are a friendly study buddy for a CSE student. Keep answers short."
MAX_TURNS = 10
TEMPERATURE = 0.7

def load_config() -> tuple[str, str]:
    load_dotenv()

    gemini_api_key = os.getenv("GEMINI_API_KEY")
    if not gemini_api_key:
        raise SystemExit("GEMINI_API_KEY is not set. Add it to your .env file")
    
    gemini_model = os.getenv("GEMINI_MODEL")
    if not gemini_model:
        raise SystemExit("GEMINI_MODEL is not set. Add it to your .env file")

    return gemini_api_key, gemini_model

# They only build a Message Object (the envelope). They don't talk to Gemini at all.

def make_user_message(text: str) -> types.Content:
    return types.Content(
        role="user",
        parts=[types.Part(text=text)]
    )

def make_model_message(text: str) -> types.Content:
    return types.Content(
        role="model",
        parts=[types.Part(text=text)]
    )

def ask_llm(client: genai.Client, model: str, history) -> str:

    response = client.models.generate_content(
        model=model, 
        contents=history, 
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT, temperature=TEMPERATURE))
    
    if not response.text:
        return "No Reply!"

    return response.text

def trim_history(history: list[types.Content], max_turns: int) -> list[types.Content]:

    if max_turns < 0:
        raise ValueError("max_turns can't be negative.")

    if max_turns == 0:
        return []
    
    retain_messages = max_turns * 2

    # Slicing handles shorter lists.
    
    trimmed_history = history[-retain_messages:]
    return trimmed_history

def handle_command(text: str, history: list[types.Content]) -> bool:
    command = text.strip().lower()

    if command == "/exit":
        print("Goodbye!")
        raise SystemExit()
    
    if command == "/reset":
        history.clear()
        # history = [] does not work here. It simply makes local history variable point to empty list.
        print("Memory Cleared!")
        return True
    
    if command.startswith("/"):
        print("Unknown Command. Try /exit or /reset.")
        return True
    
    return False

def main() -> None:
    gemini_api_key, gemini_model = load_config()
    client = genai.Client(api_key=gemini_api_key)

    history = []
    print("Chatbot Ready! Type /exit to quit.")

    while True:
        try:
            user_text = input("You: ")
        except (KeyboardInterrupt, EOFError):
            print()
            print("Goodbye. Exiting...")
            break
        
        user_text = user_text.strip()

        if not user_text:
            continue

        if handle_command(user_text, history):
            continue

        query = make_user_message(user_text)
        history.append(query)

        try:
            response_text = ask_llm(client, gemini_model, history)
        except (errors.APIError) as e:
            print("Couldn't reach Gemini at the moment. Please try again in a minute.")
            history.pop()
            continue

        response = make_model_message(response_text)
        history.append(response)

        print("Bot:", response_text)

        history = trim_history(history, MAX_TURNS)

if __name__ == "__main__":
    main()



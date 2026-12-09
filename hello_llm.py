
# EXPERIMENT A - TEMPERATURE
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types


def exp_A() -> None:
    load_dotenv()

    gemini_api_key = os.getenv("GEMINI_API_KEY")
    if not gemini_api_key:
        raise SystemExit("GEMINI_API_KEY is not set. Add it to your .env file.")
    
    gemini_model = os.getenv("GEMINI_MODEL")
    if not gemini_model:
        raise SystemExit("GEMINI_MODEL is not set. Add it to your .env file.")

    client = genai.Client(api_key=gemini_api_key)
    response = client.models.generate_content(
        model=gemini_model, 
        contents="Suggest a name for a chai cafe. Reply with only the name.", 
        config=types.GenerateContentConfig(temperature=1.5))

    print(response.text)
    token_usage = response.usage_metadata
    print(token_usage)


def exp_B() -> None:
    load_dotenv()

    gemini_api_key = os.getenv("GEMINI_API_KEY")
    gemini_model = os.getenv("GEMINI_MODEL")

    if not gemini_api_key:
            raise SystemExit("GEMINI_API_KEY is not set. Please set it in .env file.")
    if not gemini_model:
        raise SystemExit("GEMINI_MODEL is not set. Please set it in .env file.")

    client = genai.Client(api_key=gemini_api_key)

    tokens1 = client.models.count_tokens(model=gemini_model,
                                              contents="hi")
    print(tokens1)

    tokens2 = client.models.count_tokens(model=gemini_model,
                                                  contents="सबसे नज़दीकी रेलवे स्टेशन कहाँ है?")
    print(tokens2)

    tokens3 = client.models.count_tokens(model=gemini_model,
                                                      contents="def trim_history(history, max_turns): return history[-max_turns * 2:]")
    print(tokens3)
    

if __name__ == "__main__":
    exp_B()



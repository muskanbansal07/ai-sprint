"""Config Settings"""
import os
from functools import lru_cache
from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, SecretStr


class Settings(BaseModel):
    """Config the app needs, frozen after startup"""
    model_config = ConfigDict(frozen=True)
    gemini_api_key: SecretStr
    gemini_model: str


@lru_cache
def get_settings() -> Settings:
    """Load env. and get API key and Model."""
    load_dotenv()

    gemini_api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in .env.")
    
    gemini_model = os.environ.get("GEMINI_MODEL", "").strip()
    if not gemini_model:
        raise RuntimeError("GEMINI_MODEL is not set in .env.")
    
    return Settings(gemini_api_key=gemini_api_key, gemini_model=gemini_model)

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List, Optional

class Settings(BaseSettings):
    # Server
    PROJECT_NAME: str = "ODR Backend"
    API_V1_PREFIX: str = "/api"
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    CORS_ORIGINS: str = "*"  # comma-separated or "*" for all

    # MongoDB
    MONGO_URI: str
    MONGO_DB: str = "odr"

    # AI
    AI_PROVIDER: str = "huggingface"  # huggingface | mock
    EMBEDDING_MODEL: str = "nlpaueb/legal-bert-base-uncased"
    GEN_MODEL: str = "mistralai/Mistral-7B-Instruct-v0.3"
    HUGGINGFACE_API_TOKEN: Optional[str] = None

    # OCR (optional)
    TESSERACT_CMD: Optional[str] = None

    class Config:
        env_file = ".env"  # load environment variables from .env

# Instantiate settings
settings = Settings()

# Proper CORS handling
if settings.CORS_ORIGINS.strip() == "*":
    CORS_ORIGIN_LIST: List[str] = ["*"]
else:
    CORS_ORIGIN_LIST: List[str] = [o.strip() for o in settings.CORS_ORIGINS.split(",")]

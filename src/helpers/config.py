from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str
    OPEN_API_KEY: str

    FILE_ALLOWED_TYPES:list
    FILE_MAX_SIZE:int
    FILE_DEFAULT_CHUNK_SIZE:int

    MONGODB_URL:str
    MONGODB_DATABASE:str

    GENERATION_BACKEND:str
    EMBEDDING_BACKEND: str

    OPENAI_API_KEY:str = None
    OPENAI_API_URL :str = None
    COHERE_API_KEY:str = None

    GENERATION_MODEL_ID:str = None
    EMBEDDING_MODEL_ID:str = None
    EMBEDDING_MODEL_SIZE:int = None

    INPUT_DEFAULE_MAX_CHARACTERS:int = None
    GENERATION_DEFAULE_MAX_TOKENS:int = None
    GENERATION_DEFAULE_TEMPERATURE:float = None

    VECTOR_DB_BACKEND:str
    VECTOR_DB_NAME :str
    VECTOR_DB_DISTANCE_METHOD :str

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env")


def get_settings():
    return Settings()


from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load .env with override=True so it takes precedence over system env vars
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path, override=True)


class Settings(BaseSettings):
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-20250514"

    embedding_model: str = "all-MiniLM-L6-v2"

    chroma_persist_dir: str = "./chroma_db"
    chroma_collection_name: str = "pubmed_parkinsons"

    pubmed_email: str = ""
    pubmed_max_results: int = 100


settings = Settings()

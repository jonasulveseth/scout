import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for ScoutAI service."""
    
    # API Configuration
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8003"))
    
    # Scout Configuration
    MAX_URLS: int = int(os.getenv("MAX_URLS", "10"))
    TIME_LIMIT_SECONDS: int = int(os.getenv("TIME_LIMIT_SECONDS", "300"))
    SCOUT_DB_PATH: str = os.getenv("SCOUT_DB_PATH", "/opt/scoutai/data/scout.db")
    SUMMARY_QUESTION: str = os.getenv("SUMMARY_QUESTION", "Vad har vi lärt oss?")
    
    # Brain API Configuration
    BRAIN_API_URL: str = os.getenv("BRAIN_API_URL", "http://127.0.0.1:8000")
    
    # Brave Search API Configuration
    BRAVE_API_KEY: str = os.getenv("BRAVE_API_KEY", "BSATLSsdeARGcWQCF6fcJ1z_hf6cMA1")
    BRAVE_API_URL: str = os.getenv("BRAVE_API_URL", "https://api.search.brave.com/res/v1/web/search")
    
    # Ollama Configuration
    OLLAMA_URL: str = os.getenv("OLLAMA_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
    
    @classmethod
    def get_brain_ingest_url(cls) -> str:
        """Get the Brain ingest endpoint URL."""
        return f"{cls.BRAIN_API_URL}/ingest"
    
    @classmethod
    def get_brain_query_url(cls) -> str:
        """Get the Brain query endpoint URL."""
        return f"{cls.BRAIN_API_URL}/query"
    
    @classmethod
    def get_brain_collections_url(cls) -> str:
        """Get the Brain collections endpoint URL."""
        return f"{cls.BRAIN_API_URL}/collections"

config = Config() 
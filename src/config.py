"""
Configuration management for the Football Prediction Engine.

Loads environment variables and provides centralized config access.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Load environment variables from .env file
load_dotenv()

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent


class FootballDataConfig(BaseModel):
    """Configuration for Football-Data.org API."""
    
    api_key: str = Field(default="")
    base_url: str = "https://api.football-data.org/v4"
    requests_per_minute: int = 10
    
    # Competition codes
    premier_league: str = "PL"
    champions_league: str = "CL"


class AnthropicConfig(BaseModel):
    """Configuration for Anthropic Claude API."""
    
    api_key: str = Field(default="")
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096


class DatabaseConfig(BaseModel):
    """Configuration for database storage."""
    
    path: Path = PROJECT_ROOT / "data" / "predictions.db"
    

class ChromaConfig(BaseModel):
    """Configuration for ChromaDB vector store."""
    
    persist_dir: Path = PROJECT_ROOT / "data" / "chroma_db"
    collection_matches: str = "match_history"
    collection_teams: str = "team_profiles"
    collection_h2h: str = "head_to_head"
    collection_upcoming: str = "upcoming_matches"
    embedding_model: str = "all-MiniLM-L6-v2"


class Config(BaseModel):
    """Main configuration container."""
    
    football_data: FootballDataConfig = FootballDataConfig()
    anthropic: AnthropicConfig = AnthropicConfig()
    database: DatabaseConfig = DatabaseConfig()
    chroma: ChromaConfig = ChromaConfig()
    log_level: str = "INFO"
    
    @classmethod
    def load(cls) -> "Config":
        """Load configuration from environment variables."""
        return cls(
            football_data=FootballDataConfig(
                api_key=os.getenv("FOOTBALL_DATA_API_KEY", ""),
            ),
            anthropic=AnthropicConfig(
                api_key=os.getenv("ANTHROPIC_API_KEY", ""),
            ),
            database=DatabaseConfig(
                path=Path(os.getenv("DATABASE_PATH", str(PROJECT_ROOT / "data" / "predictions.db"))),
            ),
            chroma=ChromaConfig(
                persist_dir=Path(os.getenv("CHROMA_PERSIST_DIR", str(PROJECT_ROOT / "data" / "chroma_db"))),
            ),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )


# Global config instance
config = Config.load()


def get_config() -> Config:
    """Get the global configuration instance."""
    return config


def validate_config() -> dict[str, bool]:
    """Validate that required configuration is present."""
    cfg = get_config()
    
    return {
        "football_data_api_key": bool(cfg.football_data.api_key),
        "anthropic_api_key": bool(cfg.anthropic.api_key),
        "database_path_exists": cfg.database.path.parent.exists(),
        "chroma_path_exists": cfg.chroma.persist_dir.parent.exists(),
    }


if __name__ == "__main__":
    # Quick validation check
    print("Configuration Validation:")
    print("-" * 40)
    for key, valid in validate_config().items():
        status = "✓" if valid else "✗"
        print(f"  {status} {key}")

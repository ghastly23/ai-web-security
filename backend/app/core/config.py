"""
Core configuration module for AI Security Reviewer.
Loads configuration from environment variables.
"""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Application Configuration
    app_name: str = "AI Security Reviewer"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8080
    
    # Logging Configuration
    log_level: str = "INFO"
    
    # Database Configuration
    database_url: Optional[str] = None
    
    # GitHub Configuration
    github_webhook_secret: Optional[str] = None
    github_token: Optional[str] = None
    
    # Model Configuration
    model_path: str = "../model_weights"
    model_name: str = "codebert-base"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() == "development"


settings = Settings()

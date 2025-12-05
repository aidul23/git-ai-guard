"""
Configuration management for git-ai-guard
"""
import os
import yaml
from pathlib import Path
from typing import Optional
from pydantic import BaseModel


class Config(BaseModel):
    model: str = "llama3"
    ollama_url: str = "http://localhost:11434"
    message_style: str = "conventional"
    ticket_regex: str = "[A-Z]+-[0-9]+"
    max_diff_size: int = 50000  # characters
    temperature: float = 0.2


_config: Optional[Config] = None


def find_config_file() -> Optional[Path]:
    """Find .git-ai-guard.yml in current directory or parent directories"""
    current = Path.cwd()
    while current != current.parent:
        config_file = current / ".git-ai-guard.yml"
        if config_file.exists():
            return config_file
        current = current.parent
    return None


def load_config() -> Config:
    """Load configuration from file or environment variables"""
    global _config
    
    if _config is not None:
        return _config
    
    # Start with defaults
    config_dict = {
        "model": os.getenv("OLLAMA_MODEL", "llama3"),
        "ollama_url": os.getenv("OLLAMA_URL", "http://localhost:11434"),
        "message_style": os.getenv("MESSAGE_STYLE", "conventional"),
        "ticket_regex": os.getenv("TICKET_REGEX", "[A-Z]+-[0-9]+"),
        "max_diff_size": int(os.getenv("MAX_DIFF_SIZE", "50000")),
        "temperature": float(os.getenv("TEMPERATURE", "0.2")),
    }
    
    # Override with config file if found
    config_file = find_config_file()
    if config_file:
        with open(config_file, "r") as f:
            file_config = yaml.safe_load(f) or {}
            config_dict.update(file_config)
    
    _config = Config(**config_dict)
    return _config


def get_config() -> Config:
    """Get current configuration"""
    return load_config()


import os
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crewai.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class Config:
    """Configuration management class with validation and error handling"""
    
    def __init__(self):
        self._validate_environment()
    
    def _validate_environment(self) -> None:
        """Validate required environment variables"""
        required_vars = ["GEMINI_API_KEY"]
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            error_msg = f"Missing required environment variables: {', '.join(missing_vars)}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info("Environment validation passed")
    
    @property
    def gemini_api_key(self) -> str:
        """Get Gemini API key with validation"""
        key = os.getenv("GEMINI_API_KEY")
        if not key or len(key.strip()) == 0:
            raise ValueError("GEMINI_API_KEY is empty or invalid")
        return key.strip()
    
    @property
    def crew_config(self) -> Dict[str, Any]:
        """Get CrewAI configuration with defaults and validation"""
        config = {
            "verbose": self._get_bool_env("CREW_VERBOSE", True),
            "memory": self._get_bool_env("CREW_MEMORY", True),
            "max_rpm": self._get_int_env("CREW_MAX_RPM", 10),
            "max_execution_time": self._get_int_env("CREW_MAX_EXECUTION_TIME", 300)
        }
        
        # Validate configuration values
        if config["max_rpm"] <= 0:
            logger.warning("Invalid max_rpm value, using default: 10")
            config["max_rpm"] = 10
        
        if config["max_execution_time"] <= 0:
            logger.warning("Invalid max_execution_time value, using default: 300")
            config["max_execution_time"] = 300
        
        return config
    
    @property
    def gemini_model_config(self) -> Dict[str, Any]:
        """Get Gemini model configuration"""
        return {
            "model": os.getenv("GEMINI_MODEL", "gemini-pro"),
            "temperature": self._get_float_env("GEMINI_TEMPERATURE", 0.7),
            "max_tokens": self._get_int_env("GEMINI_MAX_TOKENS", 2048)
        }
    
    @property
    def output_config(self) -> Dict[str, Any]:
        """Get output configuration"""
        return {
            "save_to_file": self._get_bool_env("SAVE_OUTPUT_TO_FILE", True),
            "output_directory": os.getenv("OUTPUT_DIRECTORY", "outputs"),
            "include_timestamp": self._get_bool_env("INCLUDE_TIMESTAMP", True)
        }
    
    def _get_bool_env(self, key: str, default: bool) -> bool:
        """Get boolean environment variable"""
        value = os.getenv(key, str(default)).lower()
        return value in ('true', '1', 'yes', 'on')
    
    def _get_int_env(self, key: str, default: int) -> int:
        """Get integer environment variable with validation"""
        try:
            return int(os.getenv(key, str(default)))
        except ValueError:
            logger.warning(f"Invalid integer value for {key}, using default: {default}")
            return default
    
    def _get_float_env(self, key: str, default: float) -> float:
        """Get float environment variable with validation"""
        try:
            return float(os.getenv(key, str(default)))
        except ValueError:
            logger.warning(f"Invalid float value for {key}, using default: {default}")
            return default

# Global configuration instance
config = Config()

# Backward compatibility exports
GEMINI_API_KEY = config.gemini_api_key
CREW_CONFIG = config.crew_config

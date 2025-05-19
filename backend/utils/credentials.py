"""
Environment configuration for Mitra Voice Integration
This module handles loading credentials and configuration from environment variables
"""
import os
import json
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Configure logger
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class CredentialManager:
    """
    Manager for handling credentials and configuration
    Provides multiple methods for accessing secrets:
    1. From environment variables (preferred)
    2. From key files as fallback
    """
    
    def __init__(self):
        """Initialize the credential manager"""
        self.loaded_credentials = {}
        self.env_prefix = "MITRA_"
        
    def get_google_credentials(self) -> Optional[Dict[str, Any]]:
        """
        Get Google API credentials
        
        Returns:
            Dictionary with credentials or None if not available
        """
        # First try from environment variable
        creds_json = os.environ.get(f"{self.env_prefix}GOOGLE_CREDENTIALS")
        if creds_json:
            try:
                return json.loads(creds_json)
            except json.JSONDecodeError:
                logger.error("Failed to parse Google credentials from environment variable")
        
        # Try from file as fallback
        key_paths = [
            os.path.join(os.path.dirname(__file__), "..", "key.json"),
            os.path.join(os.path.dirname(__file__), "..", "..", "key.json")
        ]
        
        for path in key_paths:
            if os.path.exists(path):
                try:
                    with open(path, 'r') as f:
                        return json.load(f)
                except (json.JSONDecodeError, IOError) as e:
                    logger.error(f"Failed to read Google credentials from {path}: {str(e)}")
        
        logger.warning("Google credentials not found. Speech and text services will not work properly.")
        return None
    
    def get_config_value(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value from environment variables
        
        Args:
            key: Configuration key (without prefix)
            default: Default value if not found
            
        Returns:
            Configuration value or default
        """
        env_key = f"{self.env_prefix}{key}"
        return os.environ.get(env_key, default)
    
    def set_google_credentials_env(self, credentials_dict: Dict[str, Any]) -> bool:
        """
        Set Google credentials as environment variable
        
        Args:
            credentials_dict: Dictionary with credentials
            
        Returns:
            Success status
        """
        try:
            os.environ[f"{self.env_prefix}GOOGLE_CREDENTIALS"] = json.dumps(credentials_dict)
            return True
        except:
            return False

# Create singleton instance
credential_manager = CredentialManager()

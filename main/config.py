"""
Configuration management for Meta advertising spend tracking system.
"""
import yaml
import os
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration manager for the Meta advertising tracking system."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize configuration from YAML file."""
        self.config_path = config_path
        self.config = self._load_config()
        self._replace_env_vars()
    
    def _replace_env_vars(self):
        """Replace environment variable placeholders in config."""
        def replace_in_dict(d):
            for key, value in d.items():
                if isinstance(value, dict):
                    replace_in_dict(value)
                elif isinstance(value, str) and value.startswith('${') and value.endswith('}'):
                    env_var = value[2:-1]
                    d[key] = os.getenv(env_var, value)
        
        replace_in_dict(self.config)
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as file:
            config = yaml.safe_load(file)
        
        return config
    
    @property
    def meta_api(self) -> Dict[str, str]:
        """Get Meta API configuration."""
        return self.config.get('meta_api', {})
    
    @property
    def clients(self) -> List[Dict[str, Any]]:
        """Get client configurations."""
        return self.config.get('clients', [])
    
    @property
    def api_settings(self) -> Dict[str, str]:
        """Get API settings."""
        return self.config.get('api_settings', {})
    
    @property
    def output_settings(self) -> Dict[str, Any]:
        """Get output settings."""
        return self.config.get('output_settings', {})
    
    @property
    def report_settings(self) -> Dict[str, Any]:
        """Get report settings."""
        return self.config.get('report_settings', {})
    
    def get_client_by_name(self, client_name: str) -> Dict[str, Any]:
        """Get client configuration by name."""
        for client in self.clients:
            if client['name'] == client_name:
                return client
        raise ValueError(f"Client not found: {client_name}")
    
    def get_client_api_credentials(self, client: Dict[str, Any]) -> Dict[str, str]:
        """Get API credentials for a specific client, with fallback to agency credentials."""
        # Check if client has specific API credentials
        if 'api_override' in client and client['api_override']:
            return client['api_override']
        
        # Fallback to agency credentials
        return self.meta_api

import json
import yaml
from dotenv import dotenv_values
from typing import Any, Optional, Dict
class ConfigResolver:
    def __init__(self):
        self.env_vars = {}
        self.loaded_config: Dict[str, Any] = {}
        self.current_source: Optional[str] = None
    def load_env_variables(self, env_file: str = ".env") -> None:
        """Load environment variables from .env file"""
        self.env_vars = dotenv_values(env_file)
        print(f"Loaded {len(self.env_vars)} environment variables from {env_file}")
    def _resolve_value(self, value: Any) -> Any:
        """Recursively resolve environment variables in values"""
        if isinstance(value, dict):
            return {k: self._resolve_value(v) for k, v in value.items()}
        if isinstance(value, list):
            return [self._resolve_value(item) for item in value]
        if isinstance(value, str) and value.startswith('${') and value.endswith('}'):
            env_var = value[2:-1]
            return self.env_vars.get(env_var, value)
        return value
    def load_config(self, source: str, file_path: str) -> None:
        """Load and cache configuration from file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if source in ['yaml', 'yml']:
                    raw_config = yaml.safe_load(f)
                elif source == 'json':
                    raw_config = json.load(f)
                else:
                    raise ValueError(f"Unsupported config type: {source}")
            # Resolve environment variables in the configuration
            self.loaded_config = self._resolve_value(raw_config)
            self.current_source = source
            print(f"Successfully loaded configuration from {file_path}")
        except Exception as e:
            raise RuntimeError(f"Failed to load configuration: {str(e)}")
    def get(self, path: str = "", default: Any = None) -> Any:
        """Get configuration value using dot-separated path"""
        keys = path.split('.') if path else []
        value = self.loaded_config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value
    # Site-specific helper methods
    def get_site_config(self, site_name: str) -> Dict[str, Any]:
        """Get configuration for a specific survey site"""
        return self.get(f"sites.{site_name}", {})
    def get_default_site_config(self) -> Dict[str, Any]:
        """Get configuration for the default survey site"""
        default_site = self.get("selenium.default_site", "cpxresearch")
        return self.get_site_config(default_site)
    @property
    def selenium_settings(self) -> Dict[str, Any]:
        """Get selenium configuration settings"""
        return self.get("selenium", {})
    @property
    def proxy_settings(self) -> Dict[str, Any]:
        """Get proxy server settings"""
        return self.get("proxy", {})
    @property
    def ai_settings(self) -> Dict[str, Any]:
        """Get AI model settings"""
        return self.get("ai", {})

import openai
from ollama import Client
from groq import Groq
import os
from pathlib import Path
from typing import Optional, Dict
from utils.ConfigResolver import ConfigResolver
class AIModelError(Exception):
    """Custom exception for AI model errors"""
    pass
class AIModelClient:
    def __init__(self):
        self.config = ConfigResolver()
        self.config.load_env_variables()
        self.config.load_config('json', 'config.json')
        # Load AI configuration
        self.ai_config = self.config.ai_settings
        self.model: str = self.ai_config.get('model', 'gpt-4o')
        self.system_prompt: str = self._load_system_prompt()
        self.api_keys: Dict[str, str] = self._load_api_keys()
    def _load_system_prompt(self) -> str:
        """Load system prompt from file"""
        prompt_path = self.ai_config.get('prompts.SYS_PROMPT', '')
        if not prompt_path or not Path(prompt_path).exists():
            raise AIModelError(f"System prompt file not found: {prompt_path}")
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    def _load_api_keys(self) -> Dict[str, str]:
        """Load required API keys from environment"""
        keys = {
            'openai': os.getenv('OPENAI_API_KEY'),
            'groq': os.getenv('GROQ_API_KEY'),
            'ollama': None  # Ollama typically doesn't require an API key
        }
        missing = [k for k, v in keys.items() if v is None and k != 'ollama']
        if missing:
            raise AIModelError(f"Missing API keys for: {', '.join(missing)}")
        return keys
    def generate_text(self, prompt: str, max_tokens: int = 150) -> str:
        """Generate text response using configured AI model"""
        try:
            if self.model.startswith('gpt-'):
                return self._generate_openai(prompt, max_tokens)
            elif 'llama' in self.model:
                return self._generate_ollama(prompt, max_tokens)
            elif 'mixtral' in self.model:
                return self._generate_groq(prompt, max_tokens)
            else:
                raise AIModelError(f"Unsupported model: {self.model}")
        except Exception as e:
            raise AIModelError(f"Generation failed: {str(e)}") from e
    def _generate_openai(self, prompt: str, max_tokens: int) -> str:
        """Generate using OpenAI's API"""
        openai.api_key = self.api_keys['openai']
        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    def _generate_ollama(self, prompt: str, max_tokens: int) -> str:
        """Generate using local Ollama service"""
        try:
            client = Client(host='http://localhost:11434')
            response = client.chat(
                model=self.model,
                options={'num_predict': max_tokens},
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            return response['message']['content'].strip()
        except Exception as e:
            raise AIModelError(f"Ollama error: {str(e)}") from e
    def _generate_groq(self, prompt: str, max_tokens: int) -> str:
        """Generate using Groq's API"""
        try:
            client = Groq(api_key=self.api_keys['groq'])
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=max_tokens,
                stream=False
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise AIModelError(f"Groq error: {str(e)}") from e

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from typing import Union

import json
import urllib.request

MODELS = {
    "google": [
        ("Gemini 3 Pro Preview 🧪", "gemini-3-pro-preview"),
        ("Gemini 2.5 Pro 🧠", "gemini-2.5-pro"),
        ("Gemini 2.5 Flash ⚡", "gemini-2.5-flash"),
        ("Gemini 2.5 Flash Lite 💡", "gemini-2.5-flash-lite"),
        ("Gemini 2 Flash ⚡", "gemini-2.0-flash"),
        ("Gemini 2 Flash Lite 💡", "gemini-2.0-flash-lite"),
    ],
    "openai": [
        ("OpenAI o1 (Raciocínio) 🧠", "o1-preview"),
        ("OpenAI o1 Mini 🔬", "o1-mini"),
        ("GPT-4o (Omni) 🚀", "gpt-4o"),
        ("GPT-4o Mini ⚡", "gpt-4o-mini"),
        ("GPT-4 Turbo 🐢", "gpt-4-turbo"),
    ],
    "anthropic": [
        ("Claude 3.5 Sonnet (New) ✨", "claude-3-5-sonnet-latest"),
        ("Claude 3.5 Haiku 💨", "claude-3-5-haiku-latest"),
        ("Claude 3 Opus 🎓", "claude-3-opus-latest"),
    ],
}


def get_ollama_models():
    url = "http://localhost:11434/api/tags"
    emoji_map = {
        "llama": "🦙",
        "mistral": "🌊",
        "qwen": "💻",
        "gemma": "💎",
        "phi": "Φ",
        "deepseek": "🧠",
        "codellama": "👨‍💻",
    }

    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            data = json.loads(response.read().decode())
            options = []
            for m in data.get("models", []):
                model_id = m["name"]
                icon = "🤖"
                for key, emoji in emoji_map.items():
                    if key in model_id.lower():
                        icon = emoji
                        break
                options.append((f"{model_id} {icon}", model_id))
            return options
    except Exception:
        return []


class Model:
    def __init__(
        self,
        model_name: str,
        provider_name: Union[str, None] = None,
        temperature: float = 0.7,
    ):
        self.model_name = model_name.lower()
        self.provider_name = provider_name.lower() if provider_name else None
        self.temperature = temperature

        self.PROVIDERS = {
            "google": {
                "keywords": ["gemini", "google"],
                "factory": lambda: ChatGoogleGenerativeAI(
                    model=self.model_name, temperature=self.temperature, max_retries=0
                ),
            },
            "openai": {
                "keywords": ["gpt", "openai"],
                "factory": lambda: ChatOpenAI(
                    model=self.model_name, temperature=self.temperature, max_retries=0
                ),
            },
            "anthropic": {
                "keywords": ["claude", "anthropic"],
                "factory": lambda: ChatAnthropic(
                    model=self.model_name, temperature=self.temperature, max_retries=0
                ),
            },
            "ollama": {
                "keywords": ["llama", "mistral", "deepseek", "qwen"],
                "factory": lambda: ChatOllama(
                    model=self.model_name, temperature=self.temperature, max_retries=0
                ),
            },
        }

    def infer_provider_from_model(self):
        if self.provider_name:
            if self.provider_name in self.PROVIDERS:
                return self.provider_name
            else:
                raise ValueError(
                    f"Provider '{self.provider_name}' is not supported. "
                    f"Available options: {', '.join(self.PROVIDERS.keys())}"
                )

        for provider, config in self.PROVIDERS.items():
            for keyword in config["keywords"]:
                if keyword in self.model_name:
                    return provider

        return "ollama"

    def get_model(self):
        if self.provider_name is None:
            self.provider_name = self.infer_provider_from_model()

        try:
            creator_function = self.PROVIDERS[self.provider_name]["factory"]
            return creator_function()
        except Exception as e:
            raise ValueError(
                f"Failed to initialize model '{self.model_name}' using provider '{self.provider_name}'. "
                f"Error detail: {str(e)}"
            )

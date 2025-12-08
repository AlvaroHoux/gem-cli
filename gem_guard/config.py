from .ai.models import get_ollama_models
from pathlib import Path
import toml

CONFIG_DIR = Path.home() / ".config" / "gem-guard"
CONFIG_FILE = CONFIG_DIR / "config.toml"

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
    "ollama": [], 
}

class ConfigManager:
    def __init__(self):
        self.config_data = {
            "language": "en",
            "provider": "google",
            "model": "gemini-2.0-flash",
        }
        self._init_models()
        self._load()

    def _init_models(self):
        ollama_models = get_ollama_models()
        if ollama_models:
            MODELS["ollama"] = ollama_models
        else:
            MODELS["ollama"] = [("⚠️ Ollama não detectado", "none")]

    def _load(self):
        try:
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    saved = toml.load(f)
                    self.config_data.update(saved)
            
            provider = self.config_data["provider"]
            model = self.config_data["model"]
            current_options = [m[1] for m in MODELS.get(provider, [])]

            if model not in current_options and current_options:
                self.config_data["model"] = current_options[0]

        except Exception as e:
            print(f"Config load error: {e}")

    def save(self):
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                toml.dump(self.config_data, f)
        except Exception as e:
            print(f"Config save error: {e}")

    def get(self, key):
        return self.config_data.get(key)

    def set(self, key, value):
        self.config_data[key] = value
        self.save()

    def get_models(self, provider):
        return MODELS.get(provider, [])
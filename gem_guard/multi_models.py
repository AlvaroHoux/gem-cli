from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from typing import Union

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
                    model=self.model_name, temperature=self.temperature
                ),
            },
            "openai": {
                "keywords": ["gpt", "openai"],
                "factory": lambda: ChatOpenAI(
                    model=self.model_name, temperature=self.temperature
                ),
            },
            "anthropic": {
                "keywords": ["claude", "anthropic"],
                "factory": lambda: ChatAnthropic(
                    model=self.model_name, temperature=self.temperature
                ),
            },
            "ollama": {
                "keywords": ["llama", "mistral", "deepseek", "qwen"],
                "factory": lambda: ChatOllama(
                    model=self.model_name, temperature=self.temperature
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

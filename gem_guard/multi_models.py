from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

MODELS = [
    {
        "names": ["google", "gemini"],
        "llm": lambda model_name, temperature: ChatGoogleGenerativeAI(
            model=model_name or "gemini-2.0-flash", temperature=temperature
        ),
    },
    {
        "names": ["openai", "gpt", "chatgpt"],
        "llm": lambda model_name, temperature: ChatOpenAI(
            model=model_name or "gpt-4o", temperature=temperature
        ),
    },
    {
        "names": ["anthropic", "claude"],
        "llm": lambda model_name, temperature: ChatAnthropic(
            model=model_name or "claude-3-5-sonnet-20240620", temperature=temperature
        ),
    },
]


def get_model(provider_name: str, model_name=None, temperature=0.7):
    provider_name = provider_name.lower()

    for model in MODELS:
        if provider_name not in model["names"]:
            continue
        return model["llm"](model_name, temperature)

    valid_names = [name for m in MODELS for name in m["names"]]

    raise ValueError(
        f"Provider {provider_name} not supported. Options: {', '.join(valid_names)}"
    )

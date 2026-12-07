
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class AppConfig:
    """Guarda los parámetros necesarios para ejecutar el pipeline."""

    ai_mode: str = "mock"
    ai_provider: str = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    nvidia_api_key: str = ""
    nvidia_model: str = ""
    log_level: str = "INFO"
    model_path: str = "modelos/divisas_model.joblib"


def load_config(ai_mode: str | None = None) -> AppConfig:
    """Lee la configuración desde las variables de entorno."""

    config = AppConfig(
        ai_mode=(ai_mode or os.getenv("AI_MODE", "mock")).lower(),
        ai_provider=os.getenv("AI_PROVIDER", "openai").lower(),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        nvidia_api_key=os.getenv("NVIDIA_API_KEY", ""),
        nvidia_model=os.getenv("NVIDIA_MODEL", ""),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        model_path=os.getenv(
            "MODEL_PATH",
            "modelos/divisas_model.joblib",
        ),
    )

    if config.ai_mode not in ("mock", "real"):
        raise ValueError("AI_MODE debe ser 'mock' o 'real'")

    if config.ai_provider not in ("openai", "nvidia"):
        raise ValueError("AI_PROVIDER debe ser 'openai' o 'nvidia'")

    if config.ai_mode == "real":
        if config.ai_provider == "openai" and not config.openai_api_key:
            raise ValueError("Falta OPENAI_API_KEY")

        if config.ai_provider == "nvidia" and not config.nvidia_api_key:
            raise ValueError("Falta NVIDIA_API_KEY")

    if not config.model_path.strip():
        raise ValueError("MODEL_PATH no puede estar vacío")

    return config

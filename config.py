"""
Configuración global centralizada para DISAFY Bot.
Lee y valida variables de entorno mediante Pydantic Settings.
Soporta proveedores: OpenAI, Google Gemini (AI Studio), Groq, OpenRouter.
"""

from typing import List, Optional, Union
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "DISAFY AI Bot API"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    SECRET_KEY: str = "disafy-dev-secret-key-2026"

    NEGOCIO_ACTIVO: str = "disafy"

    # Proveedor de IA (openai | gemini | groq)
    LLM_PROVIDER: str = "gemini"
    OPENAI_API_KEY: str = Field(default="")
    GEMINI_API_KEY: str = Field(default="")
    LLM_MODEL: str = "gemini-3.5-flash-lite"
    LLM_BASE_URL: Optional[str] = "https://generativelanguage.googleapis.com/v1beta/openai/"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    LLM_TEMPERATURE: float = 0.0  # Determinista para cero alucinaciones
    LLM_MAX_TOKENS: int = 1000

    # CORS
    CORS_ORIGINS: Union[str, List[str]] = ["*"]

    # RAG y Rutas
    RUTA_CONOCIMIENTO: str = "negocio/disafy/conocimiento"
    RUTA_FAISS_INDEX: str = "negocio/disafy/conocimiento/faiss_index.bin"
    UMBRAL_SIMILITUD_RAG: float = 0.19

    # Base de datos (Fase 2)
    DATABASE_URL: str = "sqlite:///data/disafy_bot.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def get_api_key(self) -> str:
        """Obtiene la clave de API activa según el proveedor configurado o detectado."""
        if self.GEMINI_API_KEY:
            return self.GEMINI_API_KEY
        if self.OPENAI_API_KEY:
            return self.OPENAI_API_KEY
        return ""

    def get_base_url(self) -> Optional[str]:
        """Retorna la URL base correspondiente para Gemini o proveedores compatibles."""
        key = self.get_api_key()
        if self.LLM_BASE_URL:
            return self.LLM_BASE_URL
        if key.startswith("AQ.") or self.LLM_PROVIDER == "gemini":
            return "https://generativelanguage.googleapis.com/v1beta/openai/"
        return None

    def get_cors_origins_list(self) -> List[str]:
        if isinstance(self.CORS_ORIGINS, list):
            return self.CORS_ORIGINS
        if self.CORS_ORIGINS == "*":
            return ["*"]
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()

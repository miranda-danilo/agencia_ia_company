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
    SECRET_KEY: str = "change-me-in-production"

    NEGOCIO_ACTIVO: str = "disafy"

    # Proveedor de IA (openai | gemini | groq)
    LLM_PROVIDER: str = "gemini"
    OPENAI_API_KEY: str = Field(default="")
    GEMINI_API_KEY: str = Field(default="")
    LLM_MODEL: str = "gemini-2.5-flash"
    LLM_BASE_URL: Optional[str] = None
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    LLM_TEMPERATURE: float = 0.0  # Determinista para cero alucinaciones
    LLM_MAX_TOKENS: int = 1000

    # CORS
    CORS_ORIGINS: Union[str, List[str]] = [
        "https://disafy.vercel.app",
        "https://disafy.com",
    ]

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
        if self.LLM_PROVIDER.lower() == "gemini":
            return self.GEMINI_API_KEY
        if self.LLM_PROVIDER.lower() == "openai":
            return self.OPENAI_API_KEY
        return ""

    def get_base_url(self) -> Optional[str]:
        """Retorna la URL base correspondiente para Gemini o proveedores compatibles."""
        if self.LLM_BASE_URL:
            return self.LLM_BASE_URL
        if self.LLM_PROVIDER.lower() == "gemini":
            return "https://generativelanguage.googleapis.com/v1beta/openai/"
        return None

    def get_cors_origins_list(self) -> List[str]:
        origins = (
            self.CORS_ORIGINS
            if isinstance(self.CORS_ORIGINS, list)
            else [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
        )
        if "*" in origins:
            raise ValueError("CORS_ORIGINS debe enumerar orígenes permitidos; no se admite '*'.")
        return origins


settings = Settings()

import pytest

from config import Settings


def test_clave_openai_no_se_envia_al_endpoint_de_gemini():
    settings = Settings(
        _env_file=None,
        LLM_PROVIDER="openai",
        OPENAI_API_KEY="sk-test",
        GEMINI_API_KEY="gemini-test",
        LLM_BASE_URL=None,
    )

    assert settings.get_api_key() == "sk-test"
    assert settings.get_base_url() is None


def test_configuracion_gemini_usa_su_clave_y_endpoint():
    settings = Settings(
        _env_file=None,
        LLM_PROVIDER="gemini",
        OPENAI_API_KEY="sk-test",
        GEMINI_API_KEY="gemini-test",
        LLM_BASE_URL=None,
    )

    assert settings.get_api_key() == "gemini-test"
    assert settings.get_base_url() == "https://generativelanguage.googleapis.com/v1beta/openai/"


def test_cors_no_acepta_origen_comodin():
    settings = Settings(_env_file=None, CORS_ORIGINS="*")

    with pytest.raises(ValueError, match="no se admite"):
        settings.get_cors_origins_list()

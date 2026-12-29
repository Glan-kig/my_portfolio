import pytest
from pydantic import ValidationError

from app.core.config import Settings


@pytest.mark.parametrize(
    ("origins", "expected"),
    [
        ("https://a.example, https://b.example", ["https://a.example", "https://b.example"]),
        ('["https://a.example", "https://b.example"]', ["https://a.example", "https://b.example"]),
        ("", []),
        (["https://a.example"], ["https://a.example"]),
    ],
)
def test_settings_parse_cors_origins(origins, expected):
    settings = Settings(
        _env_file=None,
        SECRET_KEY="s" * 64,
        BACKEND_CORS_ORIGINS=origins,
    )
    assert settings.BACKEND_CORS_ORIGINS == expected


def test_settings_rejects_short_secret_key():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, SECRET_KEY="too-short")
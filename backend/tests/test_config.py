from app.core.config import Settings


def test_normalize_vector_db_url_adds_http_scheme() -> None:
    settings = Settings(VECTOR_DB_URL="redditor-vector-db:10000")
    assert settings.vector_db_url == "http://redditor-vector-db:10000"


def test_normalize_vector_db_url_preserves_existing_scheme() -> None:
    settings = Settings(VECTOR_DB_URL="https://vector.example.com")
    assert settings.vector_db_url == "https://vector.example.com"


def test_normalize_vector_db_url_uses_https_for_public_hostname() -> None:
    settings = Settings(VECTOR_DB_URL="redditor-vector-db-xxxx.onrender.com")
    assert settings.vector_db_url == "https://redditor-vector-db-xxxx.onrender.com"

import pytest

from src.app.callbacks import cached_prices


@pytest.fixture(autouse=True)
def empty_cache():
    """Chaque test repart sans prix en mémoire."""
    cached_prices.cache_clear()
    yield
    cached_prices.cache_clear()

import pandas as pd
import pytest

from src.analytics.performance import align_prices
from src.data.validation import DataError

NAN = float("nan")


@pytest.fixture
def raw_prices():
    """Exemple de docs/METHODOLOGY.md : l'indice n'a pas de prix le 7 janvier."""
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"])
    return pd.DataFrame(
        {
            "^FCHI": [8000.0, 8080.0, NAN, 7920.0],
            "MC.PA": [600.0, 606.0, 612.0, 630.0],
            "TTE.PA": [50.0, 49.0, 50.0, 51.0],
        },
        index=dates,
    )


def test_align_keeps_only_common_dates(raw_prices):
    aligned = align_prices(raw_prices)
    expected = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-08"])
    assert list(aligned.index) == list(expected)


def test_align_does_not_change_prices(raw_prices):
    aligned = align_prices(raw_prices)
    assert aligned["^FCHI"].tolist() == [8000.0, 8080.0, 7920.0]
    assert len(raw_prices) == 4


def test_align_rejects_a_single_common_date(raw_prices):
    with pytest.raises(DataError, match="2 dates communes"):
        align_prices(raw_prices.iloc[1:3])


def test_align_rejects_empty_data(raw_prices):
    with pytest.raises(DataError, match="2 dates communes"):
        align_prices(raw_prices.iloc[:0])

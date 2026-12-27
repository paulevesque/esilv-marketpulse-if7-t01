import pandas as pd
import pytest

from src.analytics.performance import (
    align_prices,
    cumulative_returns,
    daily_returns,
    rebase_100,
)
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


@pytest.fixture
def prices(raw_prices):
    return align_prices(raw_prices)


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


def test_daily_returns(prices):
    result = daily_returns(prices)
    assert list(result.index) == list(prices.index[1:])
    assert result["^FCHI"].tolist() == pytest.approx([0.01, -160 / 8080])
    assert result["MC.PA"].tolist() == pytest.approx([0.01, 24 / 606])
    assert result["TTE.PA"].tolist() == pytest.approx([-0.02, 2 / 49])


def test_cumulative_returns(prices):
    result = cumulative_returns(prices)
    assert result["^FCHI"].tolist() == pytest.approx([0.0, 0.01, -0.01])
    assert result["MC.PA"].tolist() == pytest.approx([0.0, 0.01, 0.05])
    assert result["TTE.PA"].tolist() == pytest.approx([0.0, -0.02, 0.02])


def test_compounded_daily_returns_match_cumulative_return(prices):
    compounded = (1 + daily_returns(prices)).prod() - 1
    assert compounded.tolist() == pytest.approx(cumulative_returns(prices).iloc[-1].tolist())


def test_rebase_100(prices):
    result = rebase_100(prices)
    assert result.iloc[0].tolist() == [100.0, 100.0, 100.0]
    assert result.iloc[-1].tolist() == pytest.approx([99.0, 105.0, 102.0])


@pytest.mark.parametrize("function", [cumulative_returns, rebase_100])
def test_empty_prices_are_rejected(prices, function):
    with pytest.raises(DataError, match="Aucun prix"):
        function(prices.iloc[:0])

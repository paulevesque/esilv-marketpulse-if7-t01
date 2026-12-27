import pandas as pd
import pytest

from src.analytics.summary import summary_table
from src.data.validation import DataError

BENCHMARK = "^FCHI"


@pytest.fixture
def prices():
    """L'indice gagne 5 %, LVMH perd 10 % et TotalEnergies gagne 20 %."""
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"])
    return pd.DataFrame(
        {
            "^FCHI": [8000.0, 8200.0, 8400.0],
            "MC.PA": [600.0, 630.0, 540.0],
            "TTE.PA": [50.0, 55.0, 60.0],
        },
        index=dates,
    )


def test_one_row_per_ticker_in_the_same_order(prices):
    summary = summary_table(prices, BENCHMARK)
    assert list(summary.index) == ["^FCHI", "MC.PA", "TTE.PA"]
    assert list(summary.columns) == ["first_price", "last_price", "total_return", "excess_return"]


def test_first_and_last_prices(prices):
    summary = summary_table(prices, BENCHMARK)
    assert summary["first_price"].tolist() == [8000.0, 600.0, 50.0]
    assert summary["last_price"].tolist() == [8400.0, 540.0, 60.0]


def test_total_return_can_be_negative(prices):
    summary = summary_table(prices, BENCHMARK)
    assert summary["total_return"].tolist() == pytest.approx([0.05, -0.10, 0.20])


def test_excess_return_against_benchmark(prices):
    excess = summary_table(prices, BENCHMARK)["excess_return"]
    assert excess["MC.PA"] == pytest.approx(-0.15)
    assert excess["TTE.PA"] == pytest.approx(0.15)


def test_benchmark_has_no_excess_return(prices):
    assert pd.isna(summary_table(prices, BENCHMARK).loc[BENCHMARK, "excess_return"])


def test_empty_prices_are_rejected(prices):
    with pytest.raises(DataError):
        summary_table(prices.iloc[:0], BENCHMARK)

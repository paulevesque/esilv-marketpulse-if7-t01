import pandas as pd
import pytest

from src.analytics.relative import filter_period, relative_performance
from src.data.validation import DataError

BENCHMARK = "^FCHI"


@pytest.fixture
def prices():
    """L'indice gagne 10 %, LVMH 25 % et TotalEnergies 4 %."""
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"])
    return pd.DataFrame(
        {
            "^FCHI": [8000.0, 8400.0, 8800.0],
            "MC.PA": [600.0, 660.0, 750.0],
            "TTE.PA": [50.0, 49.0, 52.0],
        },
        index=dates,
    )


@pytest.fixture
def one_year():
    dates = pd.date_range("2025-06-30", "2026-06-30", freq="D")
    return pd.DataFrame({BENCHMARK: 8000.0}, index=dates)


@pytest.mark.parametrize(
    ("period", "first_date"),
    [("1M", "2026-05-30"), ("3M", "2026-03-30"), ("6M", "2025-12-30"), ("1A", "2025-06-30")],
)
def test_period_starts_from_last_available_date(one_year, period, first_date):
    result = filter_period(one_year, period)
    assert result.index[0] == pd.Timestamp(first_date)
    assert result.index[-1] == pd.Timestamp("2026-06-30")


def test_period_starts_at_next_date_when_start_is_not_quoted():
    dates = pd.to_datetime(["2026-05-29", "2026-06-01", "2026-06-30"])
    prices = pd.DataFrame({BENCHMARK: [8000.0, 8100.0, 8200.0]}, index=dates)
    assert list(filter_period(prices, "1M").index) == list(dates[1:])


def test_period_longer_than_data_keeps_everything(prices):
    pd.testing.assert_frame_equal(filter_period(prices, "1A"), prices)


def test_unknown_period_is_rejected(prices):
    with pytest.raises(ValueError, match="Période inconnue"):
        filter_period(prices, "2A")


def test_period_rejects_empty_data(prices):
    with pytest.raises(DataError, match="Aucun prix"):
        filter_period(prices.iloc[:0], "1M")


def test_asset_above_benchmark(prices):
    result = relative_performance(prices, BENCHMARK)
    assert result["MC.PA"].tolist() == pytest.approx([0.0, 0.05, 0.15])


def test_asset_below_benchmark(prices):
    result = relative_performance(prices, BENCHMARK)
    assert result["TTE.PA"].tolist() == pytest.approx([0.0, -0.07, -0.06])


def test_benchmark_is_not_in_the_result(prices):
    assert list(relative_performance(prices, BENCHMARK).columns) == ["MC.PA", "TTE.PA"]


def test_missing_benchmark_is_rejected(prices):
    with pytest.raises(DataError, match="Indice absent"):
        relative_performance(prices.drop(columns=BENCHMARK), BENCHMARK)

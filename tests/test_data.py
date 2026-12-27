from datetime import date

import pandas as pd
import pytest

from scripts.generate_sample import generate_sample
from src.data.loader import SAMPLE_PATH, load_prices, read_sample
from src.data.validation import TICKERS, DataError, validate_prices


@pytest.fixture
def prices():
    dates = pd.to_datetime(["2026-01-05", "2026-01-06"])
    return pd.DataFrame({ticker: [100.0, 101.0] for ticker in TICKERS}, index=dates)


def test_sample_respects_the_contract():
    prices = load_prices(source="sample")
    assert list(prices.columns) == TICKERS
    assert prices.index.name == "date"
    assert prices.index.tz is None
    assert prices.index.is_monotonic_increasing
    assert prices.index.is_unique
    assert (prices.dtypes == "float64").all()


def test_sample_keeps_missing_dates_as_nan():
    assert load_prices(source="sample").isna().sum().tolist() == [1, 2, 1]


def test_sample_period_includes_both_bounds():
    prices = load_prices("sample", start=date(2026, 1, 5), end=date(2026, 1, 9))
    assert len(prices) == 5


def test_sample_outside_period_is_rejected():
    with pytest.raises(DataError, match="Aucun prix"):
        load_prices("sample", start=date(2030, 1, 1))


def test_sample_file_matches_the_generator():
    pd.testing.assert_frame_equal(
        pd.read_csv(SAMPLE_PATH, parse_dates=["date"]), generate_sample(), check_dtype=False
    )


def test_unknown_source_is_rejected():
    with pytest.raises(ValueError, match="Source inconnue"):
        load_prices(source="bloomberg")


def test_validation_sorts_dates_and_columns(prices):
    shuffled = prices.iloc[::-1][TICKERS[::-1]]
    result = validate_prices(shuffled)
    assert list(result.columns) == TICKERS
    assert result.index.is_monotonic_increasing


def test_missing_column_is_rejected(prices):
    with pytest.raises(DataError, match="Séries absentes"):
        validate_prices(prices.drop(columns=TICKERS[1]))


def test_duplicate_date_is_rejected(prices):
    with pytest.raises(DataError, match="double"):
        validate_prices(pd.concat([prices, prices.iloc[[0]]]))


@pytest.mark.parametrize("bad_price", [-1.0, 0.0])
def test_non_positive_price_is_rejected(prices, bad_price):
    prices.iloc[0, 1] = bad_price
    with pytest.raises(DataError, match="négatifs ou nuls"):
        validate_prices(prices)


def test_series_without_any_price_is_rejected(prices):
    prices[TICKERS[2]] = float("nan")
    with pytest.raises(DataError, match="sans aucun prix"):
        validate_prices(prices)


@pytest.mark.parametrize(
    "content",
    ["", "date,ticker\n2026-01-05,MC.PA\n", "date,ticker,close\n2026-01-05,MC.PA,abc\n"],
)
def test_unreadable_file_is_rejected(tmp_path, content):
    path = tmp_path / "prices.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(DataError, match="illisible"):
        read_sample(path)


def test_duplicate_line_is_rejected(tmp_path):
    path = tmp_path / "prices.csv"
    line = "2026-01-05,MC.PA,100\n"
    path.write_text("date,ticker,close\n" + line + line, encoding="utf-8")
    with pytest.raises(DataError, match="double"):
        read_sample(path)


def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(DataError, match="illisible"):
        read_sample(tmp_path / "absent.csv")

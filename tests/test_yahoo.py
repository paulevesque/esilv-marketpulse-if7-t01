from datetime import date, timedelta

import pandas as pd
import pytest

from src.data.loader import load_prices
from src.data.validation import TICKERS, DataError

START, END = date(2026, 1, 5), date(2026, 1, 6)


def yahoo_table():
    """Imite Yahoo : colonnes (champ, symbole) et indice en dernier."""
    columns = pd.MultiIndex.from_product([["Adj Close", "Close"], TICKERS[::-1]])
    values = [[1.0, 2.0, 3.0, 50.0, 600.0, 8000.0], [1.0, 2.0, 3.0, 49.0, 606.0, 8080.0]]
    return pd.DataFrame(values, index=pd.to_datetime([START, END]), columns=columns)


@pytest.fixture
def fake_yahoo(monkeypatch):
    """Remplace yfinance : aucun appel à internet, et les paramètres reçus sont gardés."""

    def install(answer):
        calls = []

        def download(tickers, **options):
            calls.append(options)
            if isinstance(answer, Exception):
                raise answer
            return answer

        monkeypatch.setattr("src.data.yahoo.yf.download", download)
        return calls

    return install


def test_yahoo_respects_the_contract(fake_yahoo):
    fake_yahoo(yahoo_table())
    prices = load_prices("yahoo", START, END)
    assert list(prices.columns) == TICKERS
    assert prices.index.name == "date"
    assert prices.iloc[0].tolist() == [8000.0, 600.0, 50.0]


def test_yahoo_removes_the_timezone(fake_yahoo):
    fake_yahoo(yahoo_table().tz_localize("Europe/Paris"))
    prices = load_prices("yahoo", START, END)
    assert prices.index.tz is None
    assert prices.index[0] == pd.Timestamp(START)


def test_yahoo_request_includes_the_end_date(fake_yahoo):
    calls = fake_yahoo(yahoo_table())
    load_prices("yahoo", START, END)
    assert calls[0]["start"] == "2026-01-05"
    assert calls[0]["end"] == "2026-01-07"
    assert calls[0]["auto_adjust"] is False


def test_yahoo_is_the_default_source_until_yesterday(fake_yahoo):
    calls = fake_yahoo(yahoo_table())
    load_prices()
    yesterday = date.today() - timedelta(days=1)
    one_year_before = (pd.Timestamp(yesterday) - pd.DateOffset(years=1)).date()
    assert calls[0]["start"] == one_year_before.isoformat()
    assert calls[0]["end"] == date.today().isoformat()


@pytest.mark.parametrize("answer", [None, pd.DataFrame()])
def test_empty_answer_is_rejected(fake_yahoo, answer):
    fake_yahoo(answer)
    with pytest.raises(DataError, match="aucun prix"):
        load_prices("yahoo", START, END)


def test_answer_without_close_is_rejected(fake_yahoo):
    fake_yahoo(yahoo_table()[["Adj Close"]])
    with pytest.raises(DataError, match="clôture"):
        load_prices("yahoo", START, END)


def test_missing_ticker_is_rejected(fake_yahoo):
    table = yahoo_table()
    table[("Close", "MC.PA")] = float("nan")
    fake_yahoo(table)
    with pytest.raises(DataError, match="sans aucun prix : MC.PA"):
        load_prices("yahoo", START, END)


def test_network_failure_never_falls_back_to_sample(fake_yahoo):
    fake_yahoo(ConnectionError("pas de réseau"))
    with pytest.raises(DataError, match="indisponible"):
        load_prices("yahoo", START, END)

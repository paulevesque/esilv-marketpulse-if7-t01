from dataclasses import FrozenInstanceError

import pytest

from src.config import ASSET_A, ASSET_B, BENCHMARK


def test_universe_has_three_distinct_tickers():
    assert len({BENCHMARK.ticker, ASSET_A.ticker, ASSET_B.ticker}) == 3


def test_apple_is_not_an_asset():
    assert "AAPL" not in {ASSET_A.ticker, ASSET_B.ticker}


def test_instruments_share_exchange_and_currency():
    for asset in (ASSET_A, ASSET_B):
        assert asset.exchange == BENCHMARK.exchange
        assert asset.currency == BENCHMARK.currency


def test_instrument_is_immutable():
    with pytest.raises(FrozenInstanceError):
        ASSET_A.ticker = "AAPL"

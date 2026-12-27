import pandas as pd
import pytest

from src.app.callbacks import controls, update_page
from src.app.main import create_app
from src.data.loader import load_prices, read_sample
from src.data.validation import DataError


@pytest.fixture
def fake_load(monkeypatch):
    """Remplace le chargement par l'échantillon et note les sources demandées."""
    requested = []

    def load(source):
        requested.append(source)
        return load_prices("sample")

    monkeypatch.setattr("src.app.callbacks.load_prices", load)
    return requested


def lines(graph):
    return graph.figure.data


def test_controls_offer_every_choice():
    bar = controls()
    assert list(bar["period"].options) == ["1M", "3M", "6M", "1A"]
    assert list(bar["metric"].options) == ["base100", "cumulative", "relative"]
    assert list(bar["source"].options) == ["yahoo", "sample"]


def test_app_connects_the_controls_to_the_page():
    app = create_app(source="sample")
    assert app.layout["source"].value == "sample"
    (callback,) = app.callback_map.values()
    assert [item["id"] for item in callback["inputs"]] == ["period", "metric", "source"]


def test_startup_and_first_update_call_yahoo_once(monkeypatch):
    calls = []

    def fake_yahoo(start, end):
        calls.append((start, end))
        return read_sample()

    monkeypatch.setattr("src.data.loader.read_yahoo", fake_yahoo)
    create_app()
    update_page("1A", "base100", "yahoo")
    assert len(calls) == 1


def test_period_change_restarts_base_100():
    info, _, graph, _ = update_page("1M", "base100", "sample")
    assert "30/10/2026 au 30/11/2026" in info
    assert [line.y[0] for line in lines(graph)] == [100.0, 100.0, 100.0]
    assert pd.Timestamp(lines(graph)[0].x[0]) == pd.Timestamp("2026-10-30")


def test_period_change_updates_the_table():
    one_month = update_page("1M", "base100", "sample")[3]
    one_year = update_page("1A", "base100", "sample")[3]
    assert str(one_month) != str(one_year)


@pytest.mark.parametrize(
    ("metric", "names"),
    [
        ("base100", ["CAC 40", "LVMH", "TotalEnergies"]),
        ("cumulative", ["CAC 40", "LVMH", "TotalEnergies"]),
        ("relative", ["LVMH", "TotalEnergies"]),
    ],
)
def test_metric_change_updates_the_lines(metric, names):
    graph = update_page("1A", metric, "sample")[2]
    assert [line.name for line in lines(graph)] == names


def test_banner_is_shown_only_for_the_sample(fake_load):
    assert update_page("1A", "base100", "sample")[1].className == "sample-banner"
    assert update_page("1A", "base100", "yahoo")[1] is None
    assert fake_load == ["sample", "yahoo"]


def test_prices_are_loaded_once_per_source(fake_load):
    update_page("1A", "base100", "yahoo")
    update_page("3M", "relative", "yahoo")
    assert fake_load == ["yahoo"]


def test_error_is_shown_then_retried(monkeypatch):
    def failing_load(source):
        raise DataError("Yahoo Finance est indisponible")

    monkeypatch.setattr("src.app.callbacks.load_prices", failing_load)
    info, message, graph, table = update_page("1A", "base100", "yahoo")
    assert message.className == "error-message"
    assert "Yahoo Finance est indisponible" in message.children
    assert (info, graph, table) == ("", None, None)

    monkeypatch.setattr("src.app.callbacks.load_prices", lambda source: load_prices("sample"))
    assert update_page("1A", "base100", "yahoo")[2] is not None

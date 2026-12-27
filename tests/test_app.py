import pytest
from dash import Dash

from src.app.main import create_app
from src.data.loader import load_prices
from src.data.validation import DataError


@pytest.fixture
def sample_app():
    return create_app(source="sample")


def test_app_is_created_with_the_instrument_names(sample_app):
    assert isinstance(sample_app, Dash)
    title = sample_app.layout.children[0].children
    assert title == "MarketPulse : LVMH et TotalEnergies face au CAC 40"


def test_page_describes_the_data(sample_app):
    info = sample_app.layout["data-info"].children
    assert "échantillon fictif" in info
    assert "01/12/2025 au 30/11/2026 (257 séances)" in info
    assert "quotidienne" in info
    assert "EUR" in info


def test_page_shows_three_lines_and_three_rows(sample_app):
    graph = sample_app.layout["chart"].children
    assert len(graph.figure.data) == 3
    _, body = sample_app.layout["indicators"].children.children
    assert len(body.children) == 3


def test_sample_source_shows_the_banner(sample_app):
    assert sample_app.layout["message"].children.className == "sample-banner"


def test_yahoo_is_the_default_source_without_banner(monkeypatch):
    requested = []

    def fake_load(source):
        requested.append(source)
        return load_prices("sample")

    monkeypatch.setattr("src.app.callbacks.load_prices", fake_load)
    app = create_app()
    assert requested == ["yahoo"]
    assert app.layout["message"].children is None
    assert "Yahoo Finance" in app.layout["data-info"].children


def test_data_error_shows_a_message_instead_of_crashing(monkeypatch):
    def failing_load(source):
        raise DataError("Yahoo Finance est indisponible")

    monkeypatch.setattr("src.app.callbacks.load_prices", failing_load)
    app = create_app()
    message = app.layout["message"].children
    assert message.className == "error-message"
    assert "Yahoo Finance est indisponible" in message.children
    assert app.layout["chart"].children is None

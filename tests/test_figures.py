import pandas as pd
import pytest

from src.app.figures import comparison_figure

DATES = pd.to_datetime(["2026-01-05", "2026-01-06"])


@pytest.fixture
def base_100():
    return pd.DataFrame(
        {"^FCHI": [100.0, 99.0], "MC.PA": [100.0, 105.0], "TTE.PA": [100.0, 102.0]}, index=DATES
    )


def test_base_100_shows_three_named_lines(base_100):
    figure = comparison_figure(base_100, "base100")
    assert [line.name for line in figure.data] == ["CAC 40", "LVMH", "TotalEnergies"]
    assert list(figure.data[1].y) == [100.0, 105.0]


def test_cumulative_returns_are_shown_in_percent(base_100):
    figure = comparison_figure(base_100 / 100 - 1, "cumulative")
    assert len(figure.data) == 3
    assert list(figure.data[1].y) == pytest.approx([0.0, 5.0])
    assert "%" in figure.layout.yaxis.title.text


def test_relative_shows_only_the_two_assets():
    data = pd.DataFrame({"MC.PA": [0.0, 0.06], "TTE.PA": [0.0, 0.03]}, index=DATES)
    figure = comparison_figure(data, "relative")
    assert [line.name for line in figure.data] == ["LVMH", "TotalEnergies"]
    assert list(figure.data[0].y) == pytest.approx([0.0, 6.0])


def test_each_series_keeps_its_color(base_100):
    all_lines = comparison_figure(base_100, "base100").data
    assets_only = comparison_figure(base_100[["MC.PA", "TTE.PA"]], "relative").data
    assert all_lines[0].line.dash == "dash"
    assert [line.line.color for line in all_lines[1:]] == [line.line.color for line in assets_only]


def test_unknown_metric_is_rejected(base_100):
    with pytest.raises(ValueError, match="Métrique inconnue"):
        comparison_figure(base_100, "volume")

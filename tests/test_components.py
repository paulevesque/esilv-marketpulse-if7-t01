import pandas as pd
import pytest

from src.app.components import format_change, format_price, kpi_cards, sample_banner


@pytest.fixture
def rows():
    """Lignes du tableau : indice à +5 %, LVMH à -10 %, TotalEnergies à +20 %."""
    summary = pd.DataFrame(
        {
            "first_price": [8000.0, 600.0, 50.0],
            "last_price": [8400.0, 540.0, 60.0],
            "total_return": [0.05, -0.10, 0.20],
            "excess_return": [float("nan"), -0.15, 0.15],
        },
        index=["^FCHI", "MC.PA", "TTE.PA"],
    )
    _, body = kpi_cards(summary).children
    return [row.children for row in body.children]


def test_price_uses_french_format():
    assert format_price(1234.5, "EUR") == "1\u202f234,50\u00a0EUR"


@pytest.mark.parametrize(
    ("value", "expected"),
    [(0.032, "+3,2"), (-0.014, "-1,4"), (0.0, "0,0"), (-0.0001, "0,0")],
)
def test_change_shows_sign_and_comma(value, expected):
    assert format_change(value, "%") == f"{expected}\u00a0%"


def test_table_shows_instrument_names(rows):
    assert [cells[0].children for cells in rows] == ["CAC 40", "LVMH", "TotalEnergies"]


def test_index_is_in_points_and_assets_in_euros(rows):
    units = [cells[1].children.split("\u00a0")[1] for cells in rows]
    assert units == ["points", "EUR", "EUR"]


def test_performance_is_in_percent(rows):
    values = [cells[2].children for cells in rows]
    assert values == ["+5,0\u00a0%", "-10,0\u00a0%", "+20,0\u00a0%"]


def test_excess_return_is_in_points_with_its_sign(rows):
    index, lvmh, total = (cells[3] for cells in rows)
    assert index.children == "–"
    assert (lvmh.children, lvmh.className) == ("-15,0\u00a0pt", "negative")
    assert (total.children, total.className) == ("+15,0\u00a0pt", "positive")


def test_banner_warns_about_fictional_data():
    assert "Données fictives" in sample_banner().children

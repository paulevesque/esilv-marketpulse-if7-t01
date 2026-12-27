"""Éléments d'affichage du dashboard : tableau d'indicateurs et bandeau d'avertissement."""

import pandas as pd
from dash import html

from src.config import ASSET_A, ASSET_B, BENCHMARK

NAMES = {item.ticker: item.name for item in (BENCHMARK, ASSET_A, ASSET_B)}
HEADERS = ["Série", "Dernier cours", "Performance", "Écart au CAC 40"]

# espaces insécables : un nombre et son unité restent sur la même ligne
THOUSANDS_SPACE = "\u202f"
UNIT_SPACE = "\u00a0"


def format_price(value: float, unit: str) -> str:
    """1234.5 et "EUR" donnent "1 234,50 EUR"."""
    number = f"{value:,.2f}".replace(",", THOUSANDS_SPACE).replace(".", ",")
    return f"{number}{UNIT_SPACE}{unit}"


def format_change(value: float, unit: str) -> str:
    """Convertit un écart décimal : 0.032 et "%" donnent "+3,2 %"."""
    rounded = round(value * 100, 1)
    number = f"{rounded:+.1f}" if rounded else "0.0"
    return f"{number.replace('.', ',')}{UNIT_SPACE}{unit}"


def excess_cell(value: float) -> html.Td:
    """Cellule d'écart à l'indice, colorée selon son signe et vide pour l'indice."""
    if pd.isna(value):
        return html.Td("–")
    rounded = round(value * 100, 1)
    sign = "positive" if rounded > 0 else "negative" if rounded < 0 else None
    return html.Td(format_change(value, "pt"), className=sign)


def kpi_cards(summary: pd.DataFrame) -> html.Table:
    """Affiche le résultat de summary_table : une ligne par série."""
    rows = []
    for ticker, values in summary.iterrows():
        unit = "points" if ticker == BENCHMARK.ticker else "EUR"
        rows.append(
            html.Tr(
                [
                    html.Th(NAMES[ticker], scope="row"),
                    html.Td(format_price(values["last_price"], unit)),
                    html.Td(format_change(values["total_return"], "%")),
                    excess_cell(values["excess_return"]),
                ]
            )
        )
    header = html.Tr([html.Th(title, scope="col") for title in HEADERS])
    return html.Table([html.Thead(header), html.Tbody(rows)], className="kpi-table")


def sample_banner() -> html.P:
    """Avertissement à afficher quand la source est l'échantillon."""
    return html.P(
        "Données fictives : ces prix sont inventés pour les tests.", className="sample-banner"
    )

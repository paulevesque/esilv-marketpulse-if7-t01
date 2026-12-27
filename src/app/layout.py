"""Contenu de la page : textes, bandeau, graphique et tableau d'indicateurs."""

import pandas as pd
from dash import dcc, html

from src.analytics.performance import rebase_100
from src.analytics.summary import summary_table
from src.app.components import kpi_cards, sample_banner
from src.app.figures import comparison_figure
from src.config import ASSET_A, ASSET_B, BENCHMARK

TITLE = f"MarketPulse : {ASSET_A.name} et {ASSET_B.name} face au {BENCHMARK.name}"
SOURCES = {"yahoo": "Yahoo Finance", "sample": "échantillon fictif"}
DIVIDEND_NOTE = (
    "Les dividendes ne sont pas comptés, ni pour les actions ni pour l'indice. "
    "La performance affichée est donc inférieure au gain réel d'un actionnaire."
)


def data_info(prices: pd.DataFrame, source: str) -> str:
    """Décrit les données affichées : source, période réelle, fréquence et unités."""
    first, last = prices.index[0], prices.index[-1]
    return (
        f"Source : {SOURCES[source]} | "
        f"Période : {first:%d/%m/%Y} au {last:%d/%m/%Y} ({len(prices)} séances) | "
        "Fréquence : quotidienne | "
        "Unités : points pour l'indice, EUR pour les actions"
    )


def error_message(error: Exception) -> html.P:
    """Message affiché à la place des résultats quand les données manquent."""
    return html.P(f"Données indisponibles : {error}.", className="error-message")


def page_layout(info: str = "", message=None, chart=None, indicators=None) -> html.Div:
    """Place les zones de la page. Chaque zone a un id pour être mise à jour."""
    return html.Div(
        [
            html.H1(TITLE),
            html.P(info, id="data-info"),
            html.Div(id="controls"),
            html.Div(message, id="message"),
            html.Div(chart, id="chart"),
            html.Div(indicators, id="indicators"),
            html.P(DIVIDEND_NOTE),
        ]
    )


def results_layout(prices: pd.DataFrame, source: str) -> html.Div:
    """Page complète pour des prix déjà alignés."""
    figure = comparison_figure(rebase_100(prices), "base100")
    return page_layout(
        info=data_info(prices, source),
        message=sample_banner() if source == "sample" else None,
        chart=dcc.Graph(figure=figure),
        indicators=kpi_cards(summary_table(prices, BENCHMARK.ticker)),
    )

"""Sélecteurs de la page et mise à jour des résultats."""

from datetime import date
from functools import lru_cache

import pandas as pd
from dash import Dash, Input, Output, dcc, html

from src.analytics.performance import align_prices, cumulative_returns, rebase_100
from src.analytics.relative import filter_period, relative_performance
from src.analytics.summary import summary_table
from src.app.components import kpi_cards, sample_banner
from src.app.figures import comparison_figure
from src.app.layout import data_info, error_message
from src.config import BENCHMARK
from src.data.loader import load_prices
from src.data.validation import DataError

PERIODS = {"1M": "1 mois", "3M": "3 mois", "6M": "6 mois", "1A": "1 an"}
METRICS = {
    "base100": "Base 100",
    "cumulative": "Performance cumulée",
    "relative": "Écart au CAC 40",
}
SOURCES = {"yahoo": "Yahoo Finance", "sample": "Échantillon fictif"}


def controls(source: str = "yahoo") -> html.Div:
    """Sélecteurs de période, de métrique et de source, sur une ligne."""
    return html.Div(
        [
            _selector("Période", "period", PERIODS, "1A"),
            _selector("Métrique", "metric", METRICS, "base100"),
            _selector("Source", "source", SOURCES, source),
        ],
        className="controls",
    )


def _selector(title: str, component_id: str, options: dict[str, str], value: str) -> html.Div:
    """Titre suivi d'un choix unique."""
    return html.Div(
        [html.Strong(title), dcc.RadioItems(options, value, id=component_id, inline=True)]
    )


@lru_cache(maxsize=4)
def cached_prices(source: str, day: date) -> pd.DataFrame:
    """Garde les prix en mémoire pour ne pas rappeler Yahoo à chaque clic.

    day change chaque jour, ce qui force un nouveau chargement le lendemain.
    Une erreur n'est pas gardée : le prochain clic fait un nouvel essai.
    """
    return align_prices(load_prices(source))


def metric_data(prices: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Calcule les valeurs à tracer pour la métrique choisie."""
    if metric == "cumulative":
        return cumulative_returns(prices)
    if metric == "relative":
        return relative_performance(prices, BENCHMARK.ticker)
    return rebase_100(prices)


def update_page(period: str, metric: str, source: str) -> tuple:
    """Retourne le contenu des zones data-info, message, chart et indicators."""
    try:
        # la période est filtrée avant les calculs : la base 100 repart de son début
        prices = filter_period(cached_prices(source, date.today()), period)
    except DataError as error:
        return "", error_message(error), None, None
    return (
        data_info(prices, source),
        sample_banner() if source == "sample" else None,
        dcc.Graph(figure=comparison_figure(metric_data(prices, metric), metric)),
        kpi_cards(summary_table(prices, BENCHMARK.ticker)),
    )


def register_callbacks(app: Dash) -> None:
    """Relie les sélecteurs aux zones de la page."""
    app.callback(
        Output("data-info", "children"),
        Output("message", "children"),
        Output("chart", "children"),
        Output("indicators", "children"),
        Input("period", "value"),
        Input("metric", "value"),
        Input("source", "value"),
    )(update_page)

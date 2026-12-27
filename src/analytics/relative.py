"""Choix de la période et écart de performance des actions face à l'indice."""

import pandas as pd

from src.analytics.performance import cumulative_returns
from src.data.validation import DataError

PERIOD_MONTHS = {"1M": 1, "3M": 3, "6M": 6, "1A": 12}


def filter_period(prices: pd.DataFrame, period: str) -> pd.DataFrame:
    """Garde les derniers mois, comptés depuis la dernière date disponible.

    Si la période dépasse l'historique, toutes les dates sont conservées.
    """
    if period not in PERIOD_MONTHS:
        raise ValueError(f"Période inconnue : {period}")
    if prices.empty:
        raise DataError("Aucun prix disponible pour choisir une période")
    start = prices.index[-1] - pd.DateOffset(months=PERIOD_MONTHS[period])
    return prices.loc[start:]


def relative_performance(prices: pd.DataFrame, benchmark: str) -> pd.DataFrame:
    """Performance cumulée de chaque action moins celle de l'indice, en décimal."""
    if benchmark not in prices.columns:
        raise DataError(f"Indice absent des prix : {benchmark}")
    returns = cumulative_returns(prices)
    return returns.drop(columns=benchmark).sub(returns[benchmark], axis=0)

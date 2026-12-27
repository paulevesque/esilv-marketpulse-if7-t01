"""Choix de la période étudiée."""

import pandas as pd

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

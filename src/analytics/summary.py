"""Tableau récapitulatif des trois séries."""

import pandas as pd

from src.analytics.performance import cumulative_returns
from src.analytics.relative import relative_performance


def summary_table(prices: pd.DataFrame, benchmark: str) -> pd.DataFrame:
    """Résume chaque série sur la période : une ligne par symbole.

    total_return et excess_return sont en décimal (0.01 = 1 %).
    excess_return est vide pour l'indice, qui n'est pas comparé à lui-même.
    """
    # calculés en premier : lèvent DataError s'il n'y a aucun prix
    returns = cumulative_returns(prices)
    excess = relative_performance(prices, benchmark)
    return pd.DataFrame(
        {
            "first_price": prices.iloc[0],
            "last_price": prices.iloc[-1],
            "total_return": returns.iloc[-1],
            "excess_return": excess.iloc[-1],
        }
    ).reindex(prices.columns)

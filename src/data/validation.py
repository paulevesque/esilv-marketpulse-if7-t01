"""Contrôles de qualité communs à toutes les sources de prix."""

import pandas as pd

from src.config import ASSET_A, ASSET_B, BENCHMARK

TICKERS = [BENCHMARK.ticker, ASSET_A.ticker, ASSET_B.ticker]


class DataError(Exception):
    """Les données demandées sont absentes ou inutilisables."""


def validate_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Contrôle les prix et les retourne triés, l'indice en première colonne.

    Les valeurs manquantes sont conservées : l'alignement relève des calculs.
    """
    missing = [ticker for ticker in TICKERS if ticker not in prices.columns]
    if missing:
        raise DataError(f"Séries absentes : {', '.join(missing)}")
    if prices.empty:
        raise DataError("Aucun prix disponible sur la période demandée")
    if prices.index.has_duplicates:
        raise DataError("Certaines dates sont en double")

    clean = prices[TICKERS].astype(float).sort_index()
    empty = [ticker for ticker in TICKERS if clean[ticker].isna().all()]
    if empty:
        raise DataError(f"Séries sans aucun prix : {', '.join(empty)}")
    if (clean <= 0).any(axis=None):
        raise DataError("Certains prix sont négatifs ou nuls")

    clean.index.name = "date"
    clean.columns.name = None
    return clean

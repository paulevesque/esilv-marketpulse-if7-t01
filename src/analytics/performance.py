"""Rendements et base 100 des séries de prix, sans accès aux fichiers ni au réseau."""

import pandas as pd

from src.data.validation import DataError


def align_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Garde seulement les dates où toutes les séries ont un prix."""
    aligned = prices.dropna()
    if len(aligned) < 2:
        raise DataError("Il faut au moins 2 dates communes aux séries pour les comparer")
    return aligned

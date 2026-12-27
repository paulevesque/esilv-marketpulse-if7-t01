"""Rendements et base 100 des séries de prix, sans accès aux fichiers ni au réseau."""

import pandas as pd

from src.data.validation import DataError


def align_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Garde seulement les dates où toutes les séries ont un prix."""
    aligned = prices.dropna()
    if len(aligned) < 2:
        raise DataError("Il faut au moins 2 dates communes aux séries pour les comparer")
    return aligned


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Rendement entre deux dates consécutives, en décimal (0.01 = 1 %).

    La première date n'a pas de prix précédent : elle est absente du résultat.
    """
    return (prices / prices.shift(1) - 1).iloc[1:]


def cumulative_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Performance depuis la première date, en décimal."""
    return _ratio_to_first(prices) - 1


def rebase_100(prices: pd.DataFrame) -> pd.DataFrame:
    """Ramène chaque série à 100 à la première date."""
    return _ratio_to_first(prices) * 100


def _ratio_to_first(prices: pd.DataFrame) -> pd.DataFrame:
    """Divise chaque prix par le premier prix de sa série."""
    if prices.empty:
        raise DataError("Aucun prix disponible pour le calcul")
    return prices / prices.iloc[0]

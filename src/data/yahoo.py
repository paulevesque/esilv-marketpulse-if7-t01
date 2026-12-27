"""Acquisition des prix de clôture quotidiens depuis Yahoo Finance."""

from datetime import date, timedelta

import pandas as pd
import yfinance as yf

from src.data.validation import TICKERS, DataError


def read_yahoo(start: date, end: date) -> pd.DataFrame:
    """Retourne une colonne de prix par symbole, dates de début et de fin incluses."""
    try:
        data = yf.download(
            TICKERS,
            start=start.isoformat(),
            end=(end + timedelta(days=1)).isoformat(),  # Yahoo exclut la date de fin
            auto_adjust=False,  # clôture non ajustée des dividendes, comme l'indice
            progress=False,
        )
    except Exception as exc:  # yfinance lève des erreurs de types très variés
        raise DataError("Yahoo Finance est indisponible") from exc

    # En cas de panne, yfinance peut aussi renvoyer un tableau vide sans lever d'erreur.
    if data is None or data.empty:
        raise DataError("Yahoo Finance n'a renvoyé aucun prix")
    if "Close" not in data.columns:
        raise DataError("Yahoo Finance n'a pas renvoyé de prix de clôture")

    # Colonnes à deux niveaux (champ, symbole) : "Close" donne une colonne par symbole.
    prices = data["Close"]
    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None)
    return prices

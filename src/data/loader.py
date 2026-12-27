"""Point d'entrée unique pour charger les prix des trois séries."""

from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from src.data.validation import DataError, validate_prices
from src.data.yahoo import read_yahoo

SAMPLE_PATH = Path(__file__).resolve().parents[2] / "data" / "sample" / "prices.csv"


def read_sample(path: Path = SAMPLE_PATH) -> pd.DataFrame:
    """Lit le CSV fictif et retourne une colonne de prix par symbole."""
    try:
        rows = pd.read_csv(path, parse_dates=["date"])
        rows["close"] = rows["close"].astype(float)
        if rows.duplicated(["date", "ticker"]).any():
            raise DataError("Le fichier contient des lignes en double")
        return rows.pivot(index="date", columns="ticker", values="close")
    except (OSError, ValueError, KeyError) as exc:
        raise DataError(f"Fichier de prix illisible : {path.name}") from exc


def load_prices(
    source: str = "yahoo", start: date | None = None, end: date | None = None
) -> pd.DataFrame:
    """Charge les prix de clôture des trois séries, dates de début et de fin incluses.

    Sans dates : un an jusqu'à la veille pour "yahoo", tout le fichier pour "sample".
    """
    if source == "yahoo":
        last_day = end or date.today() - timedelta(days=1)
        first_day = start or (pd.Timestamp(last_day) - pd.DateOffset(years=1)).date()
        return validate_prices(read_yahoo(first_day, last_day))
    if source == "sample":
        first = pd.Timestamp(start) if start else None
        last = pd.Timestamp(end) if end else None
        return validate_prices(read_sample().sort_index().loc[first:last])
    raise ValueError(f"Source inconnue : {source}")

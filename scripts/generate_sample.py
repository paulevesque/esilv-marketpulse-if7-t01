"""Génère des prix FICTIFS et reproductibles pour les tests et le mode hors ligne.

Lancement : python -m scripts.generate_sample
"""

import numpy as np
import pandas as pd

from src.config import ASSET_A, ASSET_B, BENCHMARK
from src.data.loader import SAMPLE_PATH

SEED = 42
START, END = "2025-12-01", "2026-11-30"
# symbole : (prix de départ, rendement quotidien moyen, volatilité quotidienne)
PARAMETERS = {
    BENCHMARK.ticker: (8000.0, 0.0003, 0.008),
    ASSET_A.ticker: (600.0, 0.0001, 0.015),
    ASSET_B.ticker: (55.0, 0.0005, 0.012),
}
# numéros des séances retirées pour simuler des dates manquantes
MISSING_ROWS = {BENCHMARK.ticker: [40], ASSET_A.ticker: [75, 76], ASSET_B.ticker: [120]}


def generate_sample() -> pd.DataFrame:
    """Retourne un tableau long : date, ticker, close."""
    rng = np.random.default_rng(SEED)
    dates = pd.bdate_range(START, END)
    frames = []
    for ticker, (first_price, mean, volatility) in PARAMETERS.items():
        returns = rng.normal(mean, volatility, len(dates))
        returns[0] = 0.0
        close = first_price * np.cumprod(1 + returns)
        frame = pd.DataFrame({"date": dates, "ticker": ticker, "close": close.round(2)})
        frames.append(frame.drop(index=MISSING_ROWS[ticker]))
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    SAMPLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    generate_sample().to_csv(SAMPLE_PATH, index=False, lineterminator="\n")
    print(f"Données fictives écrites dans {SAMPLE_PATH}")

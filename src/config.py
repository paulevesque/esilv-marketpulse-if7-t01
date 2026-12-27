"""Univers financier du projet : un indice de référence et deux actions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Instrument:
    """Instrument financier identifié par son symbole Yahoo Finance."""

    ticker: str
    name: str
    exchange: str
    currency: str


BENCHMARK = Instrument("^FCHI", "CAC 40", "Euronext Paris", "EUR")
ASSET_A = Instrument("MC.PA", "LVMH", "Euronext Paris", "EUR")
ASSET_B = Instrument("TTE.PA", "TotalEnergies", "Euronext Paris", "EUR")

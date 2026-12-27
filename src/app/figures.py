"""Graphique comparatif de l'indice et des deux actions."""

import pandas as pd
import plotly.graph_objects as go

from src.app.components import NAMES
from src.config import ASSET_A, ASSET_B, BENCHMARK

LINES = {
    BENCHMARK.ticker: {"color": "#666666", "dash": "dash", "width": 2},
    ASSET_A.ticker: {"color": "#7a1f3d", "width": 2},
    ASSET_B.ticker: {"color": "#1f5fa8", "width": 2},
}
# métrique : (titre, titre de l'axe, multiplicateur, format au survol, niveau de départ)
METRICS = {
    "base100": ("Évolution en base 100", "Base 100 au début de la période", 1, ",.1f", 100),
    "cumulative": ("Performance cumulée", "Performance (%)", 100, "+,.1f", 0),
    "relative": ("Écart de performance avec le CAC 40", "Écart (points de %)", 100, "+,.1f", 0),
}
UNITS = {"base100": "", "cumulative": " %", "relative": " pt"}


def comparison_figure(data: pd.DataFrame, metric: str) -> go.Figure:
    """Trace une courbe par colonne de data, déjà calculée pour la métrique choisie.

    data vient de rebase_100, cumulative_returns ou relative_performance.
    Les rendements en décimal sont convertis ici en % ou en points.
    """
    if metric not in METRICS:
        raise ValueError(f"Métrique inconnue : {metric}")
    title, axis_title, factor, number_format, start_level = METRICS[metric]

    figure = go.Figure()
    for ticker in data.columns:
        figure.add_scatter(
            x=data.index,
            y=data[ticker] * factor,
            name=NAMES[ticker],
            mode="lines",
            line=LINES[ticker],
            hovertemplate=f"%{{y:{number_format}}}{UNITS[metric]}",
        )
    figure.add_hline(y=start_level, line={"color": "#999999", "width": 1})
    figure.update_layout(
        template="simple_white",
        title=title,
        font={"family": "Arial, Helvetica, sans-serif", "size": 14, "color": "#222222"},
        separators=", ",  # virgule pour les décimales, espace pour les milliers
        hovermode="x unified",
        legend={"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom"},
        margin={"l": 70, "r": 20, "t": 90, "b": 50},
    )
    figure.update_xaxes(title="Date de séance", tickformat="%d/%m/%Y", hoverformat="%d/%m/%Y")
    figure.update_yaxes(title=axis_title, showgrid=True, gridcolor="#e5e5e5")
    return figure

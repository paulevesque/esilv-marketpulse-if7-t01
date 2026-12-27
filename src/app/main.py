"""Point d'entrée du dashboard. Lancement : python -m src.app.main"""

from datetime import date

from dash import Dash

from src.app.callbacks import cached_prices, controls, register_callbacks
from src.app.layout import error_message, page_layout, results_layout
from src.data.validation import DataError


def create_app(source: str = "yahoo") -> Dash:
    """Crée l'application. Si les données manquent, la page affiche un message."""
    app = Dash(__name__, title="MarketPulse")
    try:
        prices = cached_prices(source, date.today())
        app.layout = results_layout(prices, source)
    except DataError as error:
        app.layout = page_layout(message=error_message(error))
    app.layout["controls"].children = controls(source)
    register_callbacks(app)
    return app


if __name__ == "__main__":
    create_app().run(debug=False)

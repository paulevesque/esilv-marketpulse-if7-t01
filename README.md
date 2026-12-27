# MarketPulse

Sur un an, LVMH et TotalEnergies ont-elles fait mieux ou moins bien que le CAC 40 ?

MarketPulse télécharge les cours quotidiens des trois séries, les compare sur les mêmes dates et
affiche le résultat dans un dashboard Dash. Projet final ESILV, IF7, groupe 1.

## Équipe

| Membre | Contributions principales |
|---|---|
| Alexandre Moussou (@AlexandreMoussou), référent | Structure, échantillon fictif, tableau d'indicateurs |
| Amary Diarra (@Amd19z) | Source Yahoo Finance, rendements et base 100, page et graphique |
| Paul Evesque (@paulevesque) | CI, scripts Linux, périodes et écart à l'indice, sélecteurs |

Chaque changement est passé par une issue, une branche et une PR relue par un autre membre.

## Installation

Il faut Linux (ou GitHub Codespaces), Git, Python 3.12 et un accès internet.

    git clone https://github.com/paulevesque/esilv-marketpulse-if7-t01.git
    cd esilv-marketpulse-if7-t01
    ./scripts/setup.sh

Le script crée un environnement virtuel `.venv` et installe les dépendances de `requirements.txt`.
Aucun compte ni mot de passe n'est nécessaire.

Sous Debian ou Ubuntu, si la création de `.venv` échoue : `sudo apt install python3-venv`.

## Lancement

    ./scripts/run.sh

Ouvrir ensuite http://127.0.0.1:8050. `Ctrl+C` arrête l'application.

Dans Codespaces, ouvrir le port 8050 depuis l'onglet « Ports ».

La page permet de choisir :

- la période : 1 mois, 3 mois, 6 mois ou 1 an ;
- la métrique : base 100, performance cumulée ou écart au CAC 40 ;
- la source : Yahoo Finance ou échantillon fictif.

## Tests

    ./scripts/check.sh

Ce script lance les mêmes contrôles que la CI : `ruff check .`, `ruff format --check .` et
`pytest -q`. Les tests n'utilisent pas internet.

## Architecture

    src/config.py       indice et actions étudiés
    src/data/           chargement et contrôle des prix
    src/analytics/      rendements, base 100, périodes, écart à l'indice
    src/app/            page Dash, graphique, tableau, sélecteurs
    data/sample/        échantillon fictif pour les tests
    tests/              tests automatisés
    scripts/            installation, lancement, contrôles
    .github/workflows/  intégration continue

Le chemin des données : `load_prices` charge les prix, `align_prices` garde les dates communes,
`filter_period` applique la période, puis les calculs alimentent le graphique et le tableau.

## Données

| Série | Symbole Yahoo | Unité |
|---|---|---|
| CAC 40 | `^FCHI` | points |
| LVMH | `MC.PA` | EUR |
| TotalEnergies | `TTE.PA` | EUR |

- Source : Yahoo Finance, avec la bibliothèque `yfinance`.
- Période : un an de séances quotidiennes, jusqu'à la veille.
- Prix : clôture non ajustée des dividendes, car le `^FCHI` est un indice hors dividendes.
- `data/sample/prices.csv` contient des prix inventés. La page l'indique par un bandeau, et
  l'application ne passe jamais seule de Yahoo à l'échantillon.

## Limites

- Les dividendes, les frais et les impôts ne sont pas comptés.
- Si le début de la période n'est pas un jour de bourse, le calcul part de la séance suivante : la
  variation de ce premier jour n'est pas comptée.
- Si Yahoo Finance est indisponible, la page affiche un message. Changer un sélecteur ou recharger
  la page relance un essai.
- Les cours sont gardés en mémoire pour la journée : ce n'est pas du temps réel.
- Seules ces trois séries sont prévues.
- Une performance passée ne permet pas de prévoir la suivante.

## Documentation

- [Cahier des charges](docs/PROJECT_SCOPE.md)
- [Méthodologie des calculs](docs/METHODOLOGY.md)
- [Issues et backlog](https://github.com/paulevesque/esilv-marketpulse-if7-t01/issues?q=is%3Aissue)

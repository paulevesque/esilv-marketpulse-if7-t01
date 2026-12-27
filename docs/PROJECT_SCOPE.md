# Cahier des charges : MarketPulse

## 1. Équipe

| Membre | Socle et données | Calculs | Dashboard | Documentation | Relit |
|---|---|---|---|---|---|
| Alexandre Moussou (@AlexandreMoussou), référent | Structure, données fictives | Tableau récapitulatif | Indicateurs | Cahier des charges | Paul |
| Amary Diarra (@Amd19z) | Source Yahoo Finance | Rendements, base 100 | Page et graphique | Méthodologie | Alexandre |
| Paul Evesque (@paulevesque) | CI, scripts Linux | Écart à l'indice, période | Sélecteurs, erreurs | README | Amary |

- Classe et équipe : IF7, groupe 1 (DevinciShark)
- Dépôt GitHub : https://github.com/paulevesque/esilv-marketpulse-if7-t01
- Date de remise : à confirmer par l'intervenant
- Symboles : validés par l'intervenant

## 2. Question financière

Sur un an, LVMH et TotalEnergies ont-elles fait mieux ou moins bien que le CAC 40 ?

Public visé : un lecteur qui connaît les bases de la finance et veut situer une action par
rapport à son marché.

## 3. Univers

| Rôle | Nom | Symbole Yahoo | Place | Devise |
|---|---|---|---|---|
| Indice | CAC 40 | `^FCHI` | Euronext Paris | EUR (points) |
| Action A | LVMH | `MC.PA` | Euronext Paris | EUR |
| Action B | TotalEnergies | `TTE.PA` | Euronext Paris | EUR |

Les deux actions font partie du CAC 40. Elles partagent la place et la devise de l'indice, ce
qui évite un effet de change. Leurs secteurs (luxe et énergie) réagissent à des facteurs
différents, ce qui rend la comparaison intéressante.

## 4. Données et hypothèses

- Source : Yahoo Finance, avec la bibliothèque `yfinance`, sans identifiant.
- Période : un an jusqu'à la veille, pour exclure une séance en cours.
- Fréquence : quotidienne, jours de bourse seulement.
- Prix : clôture `Close`, ajustée des divisions d'actions mais pas des dividendes. Le `^FCHI` est
  un indice hors dividendes : les trois séries sont donc comparables.
- Limite : la performance affichée n'inclut pas les dividendes reçus par un actionnaire.
- Valeurs manquantes : la couche de données les conserve. Les calculs utilisent seulement les
  dates communes aux trois séries. Aucun prix n'est inventé ni recopié.
- Hors ligne : `data/sample/prices.csv` contient des données fictives pour les tests. Le
  dashboard le signale par un bandeau.

## 5. Indicateurs et dashboard

Une page Dash contenant :

- les noms de l'indice et des deux actions, la source, la période, la fréquence et les unités ;
- un graphique comparatif des trois séries en base 100 ;
- pour chaque série : dernier cours et performance ;
- pour chaque action : écart de performance face à l'indice, en points de pourcentage ;
- un choix de période (1M, 3M, 6M, 1A), de métrique et de source ;
- un message clair si les données sont absentes ou incomplètes.

## 6. Architecture

| Dossier | Rôle |
|---|---|
| `src/config.py` | Indice et actions étudiés |
| `src/data/` | Acquisition, normalisation et contrôle des prix |
| `src/analytics/` | Rendements, base 100, écarts à l'indice |
| `src/app/` | Dashboard Dash |
| `tests/` | Tests sans accès internet |

`load_prices()` fournit un tableau : une ligne par date, une colonne par symbole, indice en
premier. C'est le contrat entre les trois couches.

| Fichier | Fonctions | Issue |
|---|---|---|
| `src/data/loader.py` | `load_prices(source, start, end)` | #1, #2 |
| `src/data/yahoo.py` | `read_yahoo` | #2 |
| `src/analytics/performance.py` | `align_prices`, `daily_returns`, `cumulative_returns`, `rebase_100` | #5 |
| `src/analytics/relative.py` | `filter_period`, `relative_performance` | #6 |
| `src/analytics/summary.py` | `summary_table` | #4 |
| `src/app/components.py` | `kpi_cards`, `sample_banner` | #7 |
| `src/app/figures.py`, `src/app/main.py` | `comparison_figure`, `create_app` | #8 |
| `src/app/layout.py` | `page_layout`, `results_layout` | #8 |
| `src/app/callbacks.py` | `controls`, `register_callbacks` | #9 |

## 7. Backlog

Les critères d'acceptation détaillés sont dans les Issues GitHub.

| Issue | Sujet | Développeur | Reviewer |
|---|---|---|---|
| #1 | Poser les fondations et les données hors ligne | Alexandre | Amary |
| #2 | Acquérir les cours depuis Yahoo Finance | Amary | Paul |
| #3 | Mettre en place la CI et les scripts Linux | Paul | Alexandre |
| #4 | Résumer la performance des trois séries | Alexandre | Amary |
| #5 | Calculer les rendements et la base 100 | Amary | Paul |
| #6 | Comparer deux instruments au benchmark | Paul | Alexandre |
| #7 | Afficher les indicateurs clés | Alexandre | Amary |
| #8 | Construire la page Dash et son graphique | Amary | Paul |
| #9 | Ajouter les sélecteurs et finaliser la livraison | Paul | Alexandre |

La version `v1.0.0` sera un tag annoté, créé par le référent après la dernière fusion.

## 8. Lancement et tests

    ./scripts/setup.sh
    ./scripts/check.sh
    ./scripts/run.sh

Le dashboard s'ouvre sur http://127.0.0.1:8050. Les détails sont dans le [README](../README.md).

## 9. Risques et exclusions

- Yahoo Finance peut être indisponible ou changer de format : message d'erreur explicite et
  mode échantillon choisi par l'utilisateur, jamais activé en silence.
- Exclus : Bloomberg, conseil en investissement, prévision de cours, déploiement, Docker et base
  de données.

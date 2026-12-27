# Méthodologie

Ce document explique les calculs de `src/analytics/performance.py`. Les rendements sont en
décimal dans le code (0,01 = 1 %) et convertis en pourcentage à l'affichage seulement.

## 1. Dates communes

`align_prices` garde les dates où les trois séries ont un prix. Les autres sont retirées.

Un prix manquant n'est jamais remplacé par celui de la veille : cela créerait un rendement de
0 % qui n'a pas existé. S'il reste moins de 2 dates communes, une `DataError` est levée.

## 2. Formules

`P(t)` est le prix de clôture à la date `t`, et `P(0)` celui de la première date commune.

| Fonction | Formule | Lecture |
|---|---|---|
| `daily_returns` | `P(t) / P(t-1) - 1` | Variation depuis la date commune précédente |
| `cumulative_returns` | `P(t) / P(0) - 1` | Performance depuis le début |
| `rebase_100` | `100 × P(t) / P(0)` | Valeur de 100 investis au début |

La base 100 permet de comparer sur un même graphique un indice à 8 000 points et une action à
50 EUR. Elle dépend de la date de départ : si la période change, il faut la recalculer.

## 3. Exemple chiffré

Prix inventés. L'indice n'a pas de prix le 07/01/2026.

| Date | CAC 40 | LVMH | TotalEnergies |
|---|---:|---:|---:|
| 05/01/2026 | 8 000 | 600 | 50 |
| 06/01/2026 | 8 080 | 606 | 49 |
| 07/01/2026 | absent | 612 | 50 |
| 08/01/2026 | 7 920 | 630 | 51 |

Le 7 janvier est retiré pour les trois séries. Résultats au 8 janvier :

| Mesure | CAC 40 | LVMH | TotalEnergies |
|---|---:|---:|---:|
| Rendement depuis le 6 janvier | -1,98 % | +3,96 % | +4,08 % |
| Performance cumulée | -1,00 % | +5,00 % | +2,00 % |
| Base 100 | 99 | 105 | 102 |

Pour LVMH : `630 / 600 - 1 = 0,05`, soit +5 %, et `100 × 630 / 600 = 105`.

Les rendements quotidiens se composent, ils ne s'additionnent pas. Pour LVMH :
`(1 + 0,01) × (1 + 0,0396) - 1 = 0,05`.

Ces valeurs sont vérifiées dans `tests/test_performance.py`.

## 4. Effet des dividendes

Les prix sont ajustés des divisions d'actions, mais pas des dividendes. Quand une action détache
un dividende, son prix baisse en théorie du même montant. L'actionnaire a pourtant reçu cette
somme : la performance affichée est donc inférieure à son gain réel.

Le `^FCHI` est lui aussi calculé hors dividendes. Les trois séries suivent la même règle, ce qui
rend la comparaison cohérente.

## 5. Limites

- Dividendes, frais et impôts ne sont pas comptés.
- Après une date retirée, un rendement « quotidien » couvre plus d'une séance.
- La performance dépend des dates de début et de fin choisies.
- LVMH et TotalEnergies font partie du CAC 40 : l'indice n'est pas indépendant des actions.
- Une performance passée ne permet pas de prévoir la suivante.

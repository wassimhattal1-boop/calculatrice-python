# Calculatrice scientifique en Python

Une calculatrice en ligne de commande qui évalue des expressions mathématiques **en toute sécurité** (sans `eval`), avec des fonctions usuelles, des variables, une dérivée numérique et une recherche de racines.

Projet réalisé en Python 3, sans aucune dépendance externe.

## Fonctionnalités

- Opérations : `+ - * / // % **` (la puissance s'écrit `**` ou `^`), parenthèses, priorités respectées.
- Fonctions : `sin cos tan asin acos atan sqrt exp ln log abs fact`.
- Constantes : `pi`, `e`.
- Variables (`x = 5`) et résultat précédent (`ans`).
- **Dérivée numérique** en un point (différence centrée).
- **Recherche de racine** avec la méthode de Newton.
- **Tracé de courbes** dessinées en texte : `trace x**2 entre -3 et 3`.
- Messages d'erreur clairs (division par zéro, domaine invalide, expression incorrecte…).

## Lancer le programme

```bash
python3 calculatrice.py
```

## Exemples

```
>>> 2 + 3 * 4
14
>>> sqrt(2)
1.414213562
>>> r = 5
>>> pi * r^2
78.53981634
>>> deriv x**2 en 3
6
>>> racine x**2-2 depuis 1
1.414213562
>>> ans * 2
2.828427125
>>> 1 / 0
Erreur : Division par zéro
```

## Lancer les tests

```bash
python3 -m unittest -v
```

Les tests couvrent les opérations, les fonctions, les erreurs, la dérivée, les racines et la sécurité (le programme refuse `__import__`, `open`, les chaînes de caractères, etc.).

## Comment ça marche

1. L'expression saisie est transformée en **arbre syntaxique** par le module `ast` de Python.
2. Un évaluateur parcourt cet arbre et n'accepte qu'une liste blanche de nœuds : nombres, opérateurs, noms connus et appels de fonctions autorisées. Tout le reste est refusé.
3. La **dérivée** est calculée par `(f(a+h) - f(a-h)) / (2h)` avec `h = 1e-5`.
4. La **méthode de Newton** itère `x ← x − f(x) / f'(x)` jusqu'à ce que `|f(x)|` soit très petit.

## Structure

```
calculatrice.py        programme principal
test_calculatrice.py   tests unitaires
README.md              ce fichier
EXPLICATIONS.md        explications du code en français simple
```

## Limites et pistes d'amélioration

- La dérivée est approchée numériquement, pas calculée symboliquement.
- Newton peut ne pas converger selon le point de départ.
- Idées : interface graphique (Tkinter), tracé de courbes plus précis avec matplotlib, historique des calculs, calcul symbolique des dérivées, nombres complexes.

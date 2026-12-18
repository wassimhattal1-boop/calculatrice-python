"""Calculatrice scientifique en ligne de commande.

Fonctionnalités :
- évaluation sûre d'expressions mathématiques (sans eval) grâce au module ast ;
- fonctions usuelles (sin, cos, sqrt, ln, ...) et constantes (pi, e) ;
- variables et résultat précédent (ans) ;
- dérivée numérique en un point ;
- recherche de racine par la méthode de Newton.
"""

import ast
import math
import operator
import re

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

OPERATEURS_BINAIRES = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

OPERATEURS_UNAIRES = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

FONCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sqrt": math.sqrt,
    "exp": math.exp,
    "ln": math.log,
    "log": math.log10,
    "abs": abs,
    "fact": math.factorial,
}

CONSTANTES = {
    "pi": math.pi,
    "e": math.e,
}

PUISSANCE_MAX = 1000  # évite les calculs démesurés du type 9**9**9


class ErreurCalcul(Exception):
    """Erreur lisible renvoyée à l'utilisateur."""


# --------------------------------------------------------------------------
# Évaluation d'expressions
# --------------------------------------------------------------------------

def evaluer(expression, variables=None):
    """Évalue une expression mathématique et renvoie un nombre.

    >>> evaluer("2 + 3 * 4")
    14
    >>> evaluer("sqrt(16) + x", {"x": 1})
    5.0
    """
    if variables is None:
        variables = {}
    texte = expression.strip().replace("^", "**")
    if not texte:
        raise ErreurCalcul("Expression vide")
    try:
        arbre = ast.parse(texte, mode="eval")
    except SyntaxError:
        raise ErreurCalcul("Expression invalide")
    try:
        return _evaluer_noeud(arbre.body, variables)
    except ZeroDivisionError:
        raise ErreurCalcul("Division par zéro")
    except OverflowError:
        raise ErreurCalcul("Résultat trop grand")
    except (ValueError, TypeError):
        raise ErreurCalcul("Opération hors du domaine de définition")


def _evaluer_noeud(noeud, variables):
    if isinstance(noeud, ast.Constant):
        if type(noeud.value) in (int, float):
            return noeud.value
        raise ErreurCalcul("Valeur non autorisée")

    if isinstance(noeud, ast.Name):
        if noeud.id in variables:
            return variables[noeud.id]
        if noeud.id in CONSTANTES:
            return CONSTANTES[noeud.id]
        raise ErreurCalcul(f"Nom inconnu : {noeud.id}")

    if isinstance(noeud, ast.BinOp):
        operation = OPERATEURS_BINAIRES.get(type(noeud.op))
        if operation is None:
            raise ErreurCalcul("Opérateur non autorisé")
        gauche = _evaluer_noeud(noeud.left, variables)
        droite = _evaluer_noeud(noeud.right, variables)
        if isinstance(noeud.op, ast.Pow) and abs(droite) > PUISSANCE_MAX:
            raise ErreurCalcul("Puissance trop grande")
        resultat = operation(gauche, droite)
        if isinstance(resultat, complex):
            raise ErreurCalcul("Le résultat n'est pas un nombre réel")
        return resultat

    if isinstance(noeud, ast.UnaryOp):
        operation = OPERATEURS_UNAIRES.get(type(noeud.op))
        if operation is None:
            raise ErreurCalcul("Opérateur non autorisé")
        return operation(_evaluer_noeud(noeud.operand, variables))

    if isinstance(noeud, ast.Call):
        if not isinstance(noeud.func, ast.Name) or noeud.func.id not in FONCTIONS:
            raise ErreurCalcul("Fonction non autorisée")
        if noeud.keywords:
            raise ErreurCalcul("Arguments nommés non autorisés")
        arguments = [_evaluer_noeud(arg, variables) for arg in noeud.args]
        return FONCTIONS[noeud.func.id](*arguments)

    raise ErreurCalcul("Expression non autorisée")


# --------------------------------------------------------------------------
# Analyse : dérivée et racines
# --------------------------------------------------------------------------

def deriver(expression, a, h=1e-5):
    """Dérivée numérique en a de l'expression (variable x).

    Utilise la différence centrée : (f(a+h) - f(a-h)) / (2h).
    """
    f_plus = evaluer(expression, {"x": a + h})
    f_moins = evaluer(expression, {"x": a - h})
    return (f_plus - f_moins) / (2 * h)


def racine(expression, x0, tolerance=1e-10, iterations_max=50):
    """Cherche une racine de l'expression (variable x) par la méthode de Newton.

    On part de x0 et on itère x <- x - f(x) / f'(x).
    """
    x = x0
    for _ in range(iterations_max):
        fx = evaluer(expression, {"x": x})
        if abs(fx) < tolerance:
            return x
        derivee = deriver(expression, x)
        if abs(derivee) < 1e-12:
            raise ErreurCalcul("Dérivée nulle : essaie un autre point de départ")
        x = x - fx / derivee
    raise ErreurCalcul("Pas de convergence : essaie un autre point de départ")


def tracer(expression, a, b, largeur=60, hauteur=20):
    """Dessine en texte la courbe de l'expression (variable x) entre a et b."""
    if a >= b:
        raise ErreurCalcul("Il faut a < b")

    # 1. On calcule la valeur de la fonction pour 'largeur' points de x.
    valeurs = []
    for colonne in range(largeur):
        x = a + (b - a) * colonne / (largeur - 1)
        try:
            y = float(evaluer(expression, {"x": x}))
        except (ErreurCalcul, OverflowError):
            y = None  # fonction non définie en ce point
        if y is not None and not math.isfinite(y):
            y = None
        valeurs.append(y)

    valeurs_valides = [y for y in valeurs if y is not None]
    if not valeurs_valides:
        raise ErreurCalcul("La fonction n'est définie nulle part sur cet intervalle")

    y_min, y_max = min(valeurs_valides), max(valeurs_valides)
    if y_min == y_max:
        y_min, y_max = y_min - 1, y_max + 1

    # 2. On prépare une grille de caractères vide, avec les axes.
    grille = [[" "] * largeur for _ in range(hauteur)]
    if y_min <= 0 <= y_max:
        ligne_axe_x = round(y_max / (y_max - y_min) * (hauteur - 1))
        for colonne in range(largeur):
            grille[ligne_axe_x][colonne] = "-"
    if a <= 0 <= b:
        colonne_axe_y = round(-a / (b - a) * (largeur - 1))
        for ligne in range(hauteur):
            grille[ligne][colonne_axe_y] = "|"

    # 3. On place une étoile pour chaque point de la courbe.
    for colonne, y in enumerate(valeurs):
        if y is None:
            continue
        ligne = round((y_max - y) / (y_max - y_min) * (hauteur - 1))
        grille[ligne][colonne] = "*"

    haut = f"y max = {formater(y_max)}"
    bas = f"y min = {formater(y_min)}   x de {formater(a)} à {formater(b)}"
    return "\n".join([haut] + ["".join(ligne) for ligne in grille] + [bas])


# --------------------------------------------------------------------------
# Affichage et boucle interactive
# --------------------------------------------------------------------------

def formater(valeur):
    """Met un nombre en forme pour l'affichage."""
    if isinstance(valeur, float) and valeur.is_integer() and abs(valeur) < 1e15:
        return str(int(valeur))
    if isinstance(valeur, float):
        return f"{valeur:.10g}"
    return str(valeur)


AIDE = """Commandes :
  2 + 3 * 4             calcul (^ ou ** pour les puissances)
  sqrt(2), sin(pi/2)    fonctions : sin cos tan asin acos atan sqrt exp ln log abs fact
  x = 5                 définir une variable
  ans                   résultat précédent
  deriv x**2 en 3       dérivée de x**2 en x = 3
  racine x**2-2 depuis 1   racine de x**2-2 (méthode de Newton)
  trace x**2 entre -3 et 3   courbe de x**2 dessinée en texte
  aide                  afficher cette aide
  quitter               sortir"""

MOTS_RESERVES = set(CONSTANTES) | set(FONCTIONS) | {"ans"}


def traiter_ligne(ligne, variables):
    """Traite une ligne saisie et renvoie le texte à afficher (ou None)."""
    ligne = ligne.strip()
    if not ligne:
        return None

    if ligne == "aide":
        return AIDE

    if ligne.startswith("deriv "):
        corps = ligne[len("deriv "):]
        if " en " not in corps:
            raise ErreurCalcul("Syntaxe : deriv <expression> en <valeur>")
        expression, point = corps.rsplit(" en ", 1)
        resultat = deriver(expression, evaluer(point, variables))
        variables["ans"] = resultat
        return formater(round(resultat, 6))

    if ligne.startswith("racine "):
        corps = ligne[len("racine "):]
        if " depuis " not in corps:
            raise ErreurCalcul("Syntaxe : racine <expression> depuis <valeur>")
        expression, depart = corps.rsplit(" depuis ", 1)
        resultat = racine(expression, evaluer(depart, variables))
        variables["ans"] = resultat
        return formater(resultat)

    if ligne.startswith("trace "):
        decoupe = re.match(r"^trace\s+(.+)\s+entre\s+(.+)\s+et\s+(.+)$", ligne)
        if not decoupe:
            raise ErreurCalcul("Syntaxe : trace <expression> entre <a> et <b>")
        expression, debut, fin = decoupe.groups()
        return tracer(expression, evaluer(debut, variables), evaluer(fin, variables))

    affectation = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.+)$", ligne)
    if affectation:
        nom, expression = affectation.groups()
        if nom in MOTS_RESERVES:
            raise ErreurCalcul(f"Nom réservé : {nom}")
        valeur = evaluer(expression, variables)
        variables[nom] = valeur
        return f"{nom} = {formater(valeur)}"

    resultat = evaluer(ligne, variables)
    variables["ans"] = resultat
    return formater(resultat)


def main():
    print("Calculatrice scientifique — tape 'aide' pour les commandes, 'quitter' pour sortir.")
    variables = {"ans": 0}
    while True:
        try:
            ligne = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if ligne.strip() in ("quitter", "exit", "q"):
            break
        try:
            affichage = traiter_ligne(ligne, variables)
        except ErreurCalcul as erreur:
            print(f"Erreur : {erreur}")
            continue
        if affichage is not None:
            print(affichage)


if __name__ == "__main__":
    main()

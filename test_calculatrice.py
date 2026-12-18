"""Tests unitaires de la calculatrice. Lancer avec : python3 -m unittest -v"""

import math
import unittest

from calculatrice import (
    ErreurCalcul,
    deriver,
    evaluer,
    formater,
    racine,
    tracer,
    traiter_ligne,
)


class TestEvaluer(unittest.TestCase):
    def test_operations_de_base(self):
        self.assertEqual(evaluer("2 + 3"), 5)
        self.assertEqual(evaluer("10 - 4"), 6)
        self.assertEqual(evaluer("6 * 7"), 42)
        self.assertEqual(evaluer("9 / 3"), 3)

    def test_priorites_et_parentheses(self):
        self.assertEqual(evaluer("2 + 3 * 4"), 14)
        self.assertEqual(evaluer("(2 + 3) * 4"), 20)
        self.assertEqual(evaluer("-2 ** 2"), -4)

    def test_puissance_avec_chapeau(self):
        self.assertEqual(evaluer("2^10"), 1024)

    def test_division_entiere_et_modulo(self):
        self.assertEqual(evaluer("17 // 5"), 3)
        self.assertEqual(evaluer("17 % 5"), 2)

    def test_fonctions_et_constantes(self):
        self.assertAlmostEqual(evaluer("sqrt(16)"), 4)
        self.assertAlmostEqual(evaluer("sin(pi / 2)"), 1)
        self.assertAlmostEqual(evaluer("ln(e)"), 1)
        self.assertAlmostEqual(evaluer("log(1000)"), 3)
        self.assertEqual(evaluer("fact(5)"), 120)

    def test_variables(self):
        self.assertEqual(evaluer("x * 2 + 1", {"x": 4}), 9)

    def test_division_par_zero(self):
        with self.assertRaises(ErreurCalcul):
            evaluer("1 / 0")

    def test_domaine_invalide(self):
        with self.assertRaises(ErreurCalcul):
            evaluer("sqrt(-1)")
        with self.assertRaises(ErreurCalcul):
            evaluer("ln(0)")

    def test_expression_invalide_ou_vide(self):
        for mauvaise in ["", "2 +", "((3)", "3 3"]:
            with self.assertRaises(ErreurCalcul):
                evaluer(mauvaise)

    def test_nom_inconnu(self):
        with self.assertRaises(ErreurCalcul):
            evaluer("y + 1")

    def test_puissance_trop_grande(self):
        with self.assertRaises(ErreurCalcul):
            evaluer("9 ** 9 ** 9")

    def test_securite_pas_de_code_arbitraire(self):
        attaques = [
            "__import__('os').system('echo piraté')",
            "().__class__",
            "open('/etc/passwd')",
            "[x for x in range(3)]",
            "'texte'",
            "lambda: 1",
        ]
        for attaque in attaques:
            with self.assertRaises(ErreurCalcul, msg=attaque):
                evaluer(attaque)


class TestAnalyse(unittest.TestCase):
    def test_derivee_de_x_carre(self):
        self.assertAlmostEqual(deriver("x**2", 3), 6, places=4)

    def test_derivee_de_sinus(self):
        self.assertAlmostEqual(deriver("sin(x)", 0), 1, places=4)

    def test_racine_de_deux(self):
        self.assertAlmostEqual(racine("x**2 - 2", 1), math.sqrt(2), places=8)

    def test_racine_derivee_nulle(self):
        with self.assertRaises(ErreurCalcul):
            racine("x**2 + 1", 0)

    def test_racine_sans_convergence(self):
        with self.assertRaises(ErreurCalcul):
            racine("x**2 + 1", 1)


    def test_resultat_complexe_refuse(self):
        with self.assertRaises(ErreurCalcul):
            evaluer("(-8) ** 0.5")

    def test_tracer_dessine_une_courbe(self):
        dessin = tracer("x**2", -3, 3)
        self.assertIn("*", dessin)
        self.assertIn("y max", dessin)

    def test_tracer_intervalle_invalide(self):
        with self.assertRaises(ErreurCalcul):
            tracer("x", 3, -3)

    def test_tracer_fonction_non_definie(self):
        with self.assertRaises(ErreurCalcul):
            tracer("sqrt(x)", -5, -1)

    def test_tracer_fonction_constante(self):
        self.assertIn("*", tracer("2", -1, 1))


class TestInterface(unittest.TestCase):
    def test_commande_trace(self):
        resultat = traiter_ligne("trace x entre -2 et 2", {"ans": 0})
        self.assertIn("*", resultat)

    def test_commande_trace_mal_ecrite(self):
        with self.assertRaises(ErreurCalcul):
            traiter_ligne("trace x**2", {"ans": 0})

    def test_formater(self):
        self.assertEqual(formater(4.0), "4")
        self.assertEqual(formater(0.1 + 0.2), "0.3")
        self.assertEqual(formater(7), "7")

    def test_affectation_et_ans(self):
        variables = {"ans": 0}
        self.assertEqual(traiter_ligne("x = 5", variables), "x = 5")
        self.assertEqual(traiter_ligne("x * 2", variables), "10")
        self.assertEqual(traiter_ligne("ans + 1", variables), "11")

    def test_nom_reserve(self):
        with self.assertRaises(ErreurCalcul):
            traiter_ligne("pi = 3", {"ans": 0})

    def test_commandes_deriv_et_racine(self):
        variables = {"ans": 0}
        self.assertEqual(traiter_ligne("deriv x**2 en 3", variables), "6")
        self.assertEqual(traiter_ligne("racine x**2-4 depuis 1", variables), "2")

    def test_syntaxe_incorrecte(self):
        with self.assertRaises(ErreurCalcul):
            traiter_ligne("deriv x**2", {"ans": 0})

    def test_ligne_vide(self):
        self.assertIsNone(traiter_ligne("   ", {"ans": 0}))


if __name__ == "__main__":
    unittest.main()

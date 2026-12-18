# Explications du code en français simple

Cette fiche sert à **comprendre** le projet pour pouvoir l'expliquer à l'oral. Aucune connaissance en programmation n'est nécessaire pour la lire.

## L'idée en une phrase

Tu écris un calcul (par exemple `2 + 3 * 4`), le programme le lit, vérifie qu'il est sans danger, puis donne le résultat.

## Les 4 parties du programme (`calculatrice.py`)

### 1. L'évaluateur (`evaluer`)
C'est le cœur du programme.
- Python sait calculer une expression avec la fonction `eval`, mais elle exécute **n'importe quel code** : quelqu'un pourrait taper une commande qui efface des fichiers. Ici, on ne l'utilise donc pas.
- À la place, le module `ast` transforme le texte en **arbre**. Pour `2 + 3 * 4`, l'arbre dit : « additionne 2 et (3 fois 4) ». Les priorités des opérations sont ainsi respectées automatiquement.
- Le programme parcourt l'arbre et n'accepte que des éléments d'une **liste autorisée** : nombres, `+ - * / ** % //`, constantes (`pi`, `e`) et fonctions connues (`sin`, `sqrt`…). Tout le reste est refusé avec un message d'erreur.
- C'est le principe de la **liste blanche** : on autorise explicitement, on n'essaie pas d'interdire au cas par cas.

### 2. La dérivée numérique (`deriver`)
Tu connais la définition : f'(a) est la limite de (f(a+h) − f(a)) / h quand h tend vers 0. Le programme prend un h très petit (0,00001) et calcule (f(a+h) − f(a−h)) / (2h). On l'appelle la **différence centrée** : elle est plus précise que la version simple.

### 3. La méthode de Newton (`racine`)
Pour trouver où f(x) = 0 :
1. On part d'un point x0.
2. On remplace x par x − f(x) / f'(x) (on suit la tangente jusqu'à l'axe des x).
3. On recommence jusqu'à ce que f(x) soit presque nul.

Si la dérivée vaut 0 ou si ça ne converge pas, le programme s'arrête avec un message.

### 4. Le tracé (`tracer`)
- On calcule la valeur de la fonction pour 60 valeurs de x régulièrement espacées.
- On prépare une grille de caractères (60 colonnes, 20 lignes) avec les axes.
- On place une étoile `*` à la bonne position pour chaque point.

## Les tests (`test_calculatrice.py`)
Un test vérifie qu'une fonction donne le bon résultat sur un exemple. Exemple : « la dérivée de x² en 3 doit valoir 6 ». Ils servent à s'assurer qu'une modification ne casse rien. Il y en a une trentaine, dont des tests de **sécurité** qui vérifient que le programme refuse du code dangereux.

## Questions probables à l'oral (avec des réponses courtes)

- **Pourquoi pas `eval` ?** Parce qu'il exécute n'importe quel code ; avec `ast` et une liste blanche, seul le calcul mathématique est possible.
- **Pourquoi une dérivée « numérique » ?** Le programme ne manipule pas de formules, il calcule des valeurs. Il approche donc la dérivée avec un h très petit.
- **Quelle est la limite de Newton ?** Selon le point de départ, il peut ne pas converger, ou tomber sur une dérivée nulle.
- **À quoi servent les tests ?** À vérifier automatiquement que tout fonctionne, et à détecter une erreur après une modification.
- **Qu'améliorerais-tu ?** Une interface graphique, un tracé avec matplotlib, une dérivée symbolique, les nombres complexes.

## Comment présenter honnêtement ce projet

Dis la vérité sur la manière dont tu l'as réalisé : par exemple « j'ai réalisé ce projet avec l'aide d'un assistant IA, puis j'ai lu et compris le code, je l'ai testé et je l'ai modifié ». Les commissions apprécient la franchise, et un projet que tu sais expliquer vaut bien plus qu'un projet dont tu ne peux pas parler.

**Pour le rendre vraiment à toi**, change au moins une chose en comprenant ce que tu fais : un message d'erreur, une nouvelle fonction dans la liste `FONCTIONS` (par exemple `"cosh": math.cosh`), ou la taille du dessin (`largeur`, `hauteur`).

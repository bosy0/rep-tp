# TP3 partie 1 : associativité en Python avec un LLM

Même question qu'au TP2 (`LLM_associativity.md`), mais en Python, le langage du TP1. Le programme est dans `python/associativity_llm.py`, copié tel quel.

## Conditions

| | |
|---|---|
| LLM | DeepSeek, interface web chat.deepseek.com |
| modèle | modèle par défaut de chat.deepseek.com |
| DeepThink | désactivé |
| recherche web | désactivée |
| date | 7 décembre 2026 |
| échange | une nouvelle conversation, un seul message, pas de relance |

## Prompt

```
Écris un programme en Python qui calcule à quelle fréquence (x+y)+z == x+(y+z), avec x, y, z des nombres. Le programme doit afficher un pourcentage.
```

## Réponse complète de DeepSeek

```
> Voici un programme Python qui teste la propriété d'associativité de l'addition sur des nombres flottants aléatoires :
>
> ```python
> import random
>
> def test_associativite(n_tests=1000000):
>     """
>     Teste si (x+y)+z == x+(y+z) pour des nombres flottants aléatoires.
>     Retourne le pourcentage de cas où l'égalité est VRAIE.
>     """
>     egalites = 0
>     
>     for _ in range(n_tests):
>         # Nombres flottants aléatoires dans une plage variée
>         x = random.uniform(-1e10, 1e10)
>         y = random.uniform(-1e10, 1e10)
>         z = random.uniform(-1e10, 1e10)
>         
>         gauche = (x + y) + z
>         droite = x + (y + z)
>         
>         if gauche == droite:
>             egalites += 1
>     
>     pourcentage = 100 * egalites / n_tests
>     return pourcentage
>
> if __name__ == "__main__":
>     pourcentage = test_associativite()
>     print(f"Pourcentage de cas où (x+y)+z == x+(y+z) : {pourcentage:.2f}%")
>     print(f"Pourcentage de cas où l'égalité est FAUSSE : {100 - pourcentage:.2f}%")
> ```
>
> ## Explications
>
> **Pourquoi l'égalité est souvent fausse ?**
> - Les nombres flottants (`float`) ont une précision limitée (norme IEEE 754).
> - Chaque addition peut introduire une erreur d'arrondi.
> - `(x+y)+z` et `x+(y+z)` peuvent donner des résultats légèrement différents.
>
> **Résultat typique :**
> - En moyenne, l'égalité est vraie dans **environ 80 à 95 %** des cas selon la plage de valeurs choisie.
> - Avec des valeurs très grandes ou très petites mélangées, le taux de réussite chute.
>
> ## Version avec des valeurs plus variées
>
> Pour observer plus de différences, on peut utiliser des exposants variés :
>
> ```python
> import random
> import math
>
> def test_associativite_varié(n_tests=100000):
>     egalites = 0
>     for _ in range(n_tests):
>         # Exposants variés pour accentuer les erreurs d'arrondi
>         x = random.uniform(-1, 1) * 10 ** random.randint(-10, 10)
>         y = random.uniform(-1, 1) * 10 ** random.randint(-10, 10)
>         z = random.uniform(-1, 1) * 10 ** random.randint(-10, 10)
>         
>         if (x + y) + z == x + (y + z):
>             egalites += 1
>     
>     return 100 * egalites / n_tests
>
> print(f"Pourcentage : {test_associativite_varié():.2f}%")
> ```
>
> Avec cette version, le pourcentage d'égalité descend souvent **en dessous de 50 %**, ce qui illustre bien que l'associativité n'est **pas garantie** en arithmétique flottante — contrairement aux mathématiques exactes.
```

## Code utilisé

`python/associativity_llm.py` : le premier programme de la réponse, copié tel quel, sans la variante. Lancé avec Python 3.14.10.

## Résultats

Pas de graine : `random` est initialisé au hasard à chaque lancement, donc le résultat change un peu.

Sur 5 lancements : 92,22 %, 92,23 %, 92,20 %, 92,22 % et 92,21 %.

Avec 1 000 000 d'essais, l'écart type attendu est d'environ 0,03 point : avoir le même résultat veut dire trouver 92,2 % à 0,1 point près.

## Ce que ce troisième programme apprend

C'est encore l'intervalle qui fait la différence. Avec les tirages du TP1 (graine 35700) ramenés sur d'autres intervalles par `a + (b - a) × u`, comme `random.uniform` (`checks/intervals.py`) :

| intervalle | pourcentage |
|---|---|
| [0, 1) (TP1) | 82,8655 % |
| [0, 1e10) | 75,4060 % |
| [-1e10, 1e10) (DeepSeek, Python) | 92,2468 % |
| [-1, 1) | 100 % |

- Le signe compte : avec des nombres positifs et négatifs, les sommes intermédiaires sont plus petites et s'arrondissent moins souvent.
- Sur [-1, 1), l'égalité est toujours vraie. Les tirages sont des multiples de 2^-52 entre -1 et 1, donc `x + y` et `y + z` sont exacts. Les deux côtés valent alors la somme exacte arrondie une seule fois, et sont donc égaux.
- En Go, DeepSeek avait pris [0, 1000) et trouvait 74,5 % ; en Python, il prend [-1e10, 1e10) et trouve 92,2 %. Ses choix changent d'une conversation à l'autre, et la réponse avec.

Le premier programme (TP1, Python) et celui-ci sont dans le même langage, avec les mêmes flottants : seule la façon de tirer les nombres change. C'est ce que les deux premiers programmes ne pouvaient pas montrer, puisqu'ils changeaient de langage et d'intervalle en même temps.

## Affirmations de DeepSeek, vérifiées

| affirmation | mesure | verdict |
|---|---|---|
| « environ 80 à 95 % selon la plage de valeurs » | 92,2 % ici, mais 75,4 % sur [0, 1e10) et 100 % sur [-1, 1) | la valeur du programme est dans la fourchette, mais la fourchette est fausse pour d'autres plages |
| variante avec des exposants variés : « souvent en dessous de 50 % » | 83,0 % à 83,2 % sur 3 lancements | faux, comme pour la variante Go du TP2 (83,4 %) |
| les arrondis IEEE 754 rendent l'addition non associative | | juste |

La variante importe `math` sans s'en servir, mais elle se lance.

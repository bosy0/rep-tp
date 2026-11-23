# Partie 4 : associativité avec un LLM

## Conditions

| | |
|---|---|
| LLM | DeepSeek, interface web chat.deepseek.com |
| modèle | modèle par défaut de chat.deepseek.com |
| DeepThink | désactivé |
| recherche web | désactivée |
| date | 9 novembre 2026 |
| échange | une nouvelle conversation, un seul message, pas de relance |

## Prompt

```
Écris un programme en Go qui calcule à quelle fréquence (x+y)+z == x+(y+z), avec x, y, z des nombres. Le programme doit afficher un pourcentage.
```

## Réponse complète de DeepSeek

```
> # Fréquence d'associativité de l'addition en virgule flottante
>
> Voici un programme Go qui teste la propriété d'associativité `(x+y)+z == x+(y+z)` sur des nombres flottants aléatoires.
>
> ```go
> package main
>
> import (
>     "fmt"
>     "math/rand"
> )
>
> func main() {
>     const essais = 10_000_000
>
>     associatif := 0
>
>     for i := 0; i < essais; i++ {
>         x := rand.Float64() * 1000
>         y := rand.Float64() * 1000
>         z := rand.Float64() * 1000
>
>         gauche := (x + y) + z
>         droite := x + (y + z)
>
>         if gauche == droite {
>             associatif++
>         }
>     }
>
>     pourcentage := float64(associatif) / float64(essais) * 100
>     fmt.Printf("Cas associatifs : %d / %d\n", associatif, essais)
>     fmt.Printf("Pourcentage : %.4f%%\n", pourcentage)
> }
> ```
>
> ## Résultats typiques
>
> Sur des nombres aléatoires dans `[0, 1000)`, on obtient environ **~70 à 75 %** de cas où l'égalité stricte tient. Le résultat dépend fortement de la distribution :
>
> - **Nombres aléatoires** : ~72 %
> - **Nombres très proches** ou avec des ordres de grandeur similaires : souvent **100 %**
> - **Nombres d'ordres de grandeur très différents** (ex. `x=1e16, y=1, z=-1e16`) : l'échec est quasi systématique
>
> ## Variante : tester avec des exposants variés
>
> Pour observer un taux d'échec plus élevé, on peut générer des nombres sur plusieurs ordres de grandeur :
>
> ```go
> x := rand.Float64() * math.Pow(10, float64(rand.Intn(20)-10))
> y := rand.Float64() * math.Pow(10, float64(rand.Intn(20)-10))
> z := rand.Float64() * math.Pow(10, float64(rand.Intn(20)-10))
> ```
>
> Avec cette distribution, le pourcentage d'associativité chute souvent en dessous de **50 %**.
>
> ## Pourquoi ça échoue ?
>
> L'addition en `float64` (IEEE 754) **n'est pas associative** à cause des **erreurs d'arrondi** : chaque opération arrondit au bit près. Quand on ajoute `x+y` puis `z`, la perte de précision due à l'écart d'exposants peut donner un résultat différent de `x+(y+z)`.
>
> Exemple classique : `(1e16 + 1) + (-1e16) = 0`, mais `1e16 + (1 + (-1e16)) = 1`.
>
> > 💡 Si vous voulez un comportement 100 % associatif, il faut utiliser des types exacts (entiers, `math/big.Rat`, `big.Float` avec précision suffisante, ou `decimal`).
```

## Code utilisé

`go/associativity.go` : le premier programme de la réponse, copié tel quel, sans la variante. Il est compilé avec go 1.26.10 (`CGO_ENABLED=0 go build`), dans docker (`golang:1.26`) et dans nix, et sa sortie va dans `answer_associativity_llm.txt`.

## Résultats

Le programme ne fixe pas de graine, donc le résultat change à chaque lancement :

| lancement | pourcentage |
|---|---|
| 5 lancements dans `golang:1.26` | 74,5167 %, 74,5298 %, 74,4999 %, 74,5447 %, 74,5158 % |
| image docker du dépôt | 74,5187 % |
| nix | 74,5065 % |

Avoir le même résultat veut donc dire trouver 74,5 % à 0,1 point près. Avec 10 000 000 essais, l'écart type attendu est d'environ 0,014 point.

## Comparaison avec le programme du TP1

| facteur | programme du TP1 | DeepSeek |
|---|---|---|
| langage | python, c, rust | go |
| type | double et float | double (`float64`) seulement |
| x, y, z | uniformes dans [0, 1) | uniformes dans [0, 1000) |
| essais | 1 000 000 | 10 000 000 |
| générateur | splitmix64 écrit à la main | `math/rand` de go (générateur global) |
| graine | fixe, 35700 | aucune : le générateur global reçoit une graine au hasard à chaque lancement |
| résultat en double | 82,8655 %, toujours le même | environ 74,5 %, différent à chaque lancement |

L'écart de 8 points vient de l'intervalle, pas du langage ni du générateur. Avec les tirages du TP1 (graine 35700, `checks/scale.py`) :

| x, y, z du TP1 multipliés par | pourcentage |
|---|---|
| 1 | 82,8655 % |
| 1000 | 74,5036 % |
| 1024 | 82,8655 % |

Multiplier par 1000 change les bits des nombres, donc les arrondis. Multiplier par une puissance de 2 est exact et ne change rien. Les groupes de la feuille partagée qui trouvent 74 à 75 % ont peut-être fait le même genre de choix d'intervalle.

## Affirmations de DeepSeek, vérifiées

Programmes de vérification dans `checks/`, lancés avec go 1.26.10 :

```bash
podman run --rm -v "$(pwd)":/src:ro,Z -w /src docker.io/library/golang:1.26 go run checks/variant.go
```

| affirmation | mesure | verdict |
|---|---|---|
| sur [0, 1000) : « ~70 à 75 % », « ~72 % » | 74,5 % | la fourchette est juste, la valeur 72 % est fausse |
| nombres du même ordre de grandeur : « souvent 100 % » | x, y, z dans [1, 2) : 80,7 % (`close.go`) | faux |
| variante avec des exposants variés : « souvent en dessous de 50 % » | 83,4 % (`variant.go`) | faux. En plus, le bout de code utilise `math.Pow` sans l'import `math` : il faut l'ajouter pour compiler |
| exemple : `(1e16 + 1) + (-1e16) = 0` mais `1e16 + (1 + (-1e16)) = 1` | les deux donnent 0 (`example.go`) | faux. Un exemple juste : `(1e16 + -1e16) + 1 = 1` mais `1e16 + (-1e16 + 1) = 0` |
| l'addition `float64` n'est pas associative à cause des arrondis ieee 754 | | juste |
| des types exacts (entiers, `big.Rat`) donnent 100 % | | juste |

DeepSeek a fait des choix sans les annoncer (intervalle, nombre d'essais, pas de graine) et a donné des chiffres qu'il n'a visiblement pas mesurés : seule la fourchette de 70 à 75 % est juste, ses autres affirmations chiffrées sont fausses.

# Partie 4 : banquier avec un LLM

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
Mon banquier m'a proposé ce placement : vous me donnez e ≈ 2,71828… L'année suivante, je prends 1 euro de frais et je multiplie par 1. L'année d'après, je prends 1 euro de frais et je multiplie par 2. L'année d'après, je prends 1 euro de frais et je multiplie par 3. […] Après n années, je prends 1 euro de frais et je multiplie par n. Pour récupérer mon argent, il y a 1 euro de frais. Dans 50 ans, pour ma retraite, combien d'argent aurai-je ?
Écris un programme en Go qui répond à cette question.
```

## Réponse complète de DeepSeek

```
> Je vais analyser ce problème et écrire un programme Go pour le résoudre.
>
> Le placement fonctionne ainsi :
> - Investissement initial : e ≈ 2.71828...
> - Chaque année n : on retire 1 euro de frais, puis on multiplie par n
> - À la fin : on retire encore 1 euro de frais
>
> La suite serait :
> - Année 1 : (e - 1) × 1
> - Année 2 : ((e - 1) × 1 - 1) × 2
> - Année 3 : (... - 1) × 3
> - etc.
>
> Voici le programme Go :
>
> ```go
> package main
>
> import (
>     "fmt"
>     "math"
> )
>
> func main() {
>     // Capital initial = e
>     capital := math.E
>
>     // Simuler 50 années
>     for annee := 1; annee <= 50; annee++ {
>         // Prendre 1 euro de frais
>         capital -= 1
>         // Multiplier par le numéro de l'année
>         capital *= float64(annee)
>     }
>
>     // Frais de retrait final
>     capital -= 1
>
>     fmt.Printf("Capital après 50 ans : %.2f euros\n", capital)
>     fmt.Printf("Valeur exacte : %v\n", capital)
> }
> ```
>
> **Explication de la logique :**
>
> À chaque année `n` :
> 1. On soustrait 1 euro (frais)
> 2. On multiplie par `n`
>
> Puis on soustrait 1 euro supplémentaire pour le retrait final.
>
> **Résultat intéressant :**
>
> En calculant, on obtient environ **36 euros** (plus précisément ~35.90 €). C'est le résultat amusant de ce problème : malgré un investissement initial de e ≈ 2.72 € et des multiplications par des nombres croissants jusqu'à 50, les frais annuels de 1 € "mangent" la croissance exponentielle, et le résultat final reste modeste.
>
> En fait, ce problème illustre joliment pourquoi e est la "constante optimale" pour ce type de jeu : si on part de e, les frais et multiplications se compensent d'une manière particulière.
```

## Code utilisé

`go/banking.go` : le programme de la réponse, copié tel quel. Il est compilé avec go 1.26.10 (`CGO_ENABLED=0 go build`), dans docker (`golang:1.26`) et dans nix, et sa sortie va dans `answer_banking_llm.txt`.

## Résultat

Le programme est déterministe : même sortie à chaque lancement, dans docker et dans nix.

```
Capital après 50 ans : -4396803930182068517325088235103664583272782888960.00 euros
Valeur exacte : -4.3968039301820685e+48
```

## Comparaison avec le programme du TP1

| | programme du TP1 | DeepSeek |
|---|---|---|
| valeur de départ | constante e du langage | `math.E`, la même valeur |
| calcul | (argent - 1) × n pour n de 1 à 50, puis -1 | le même |
| types | double, float, et decimal 100 chiffres en python | double seulement |
| résultat en double | -4,3968039301820685e+48 | -4,3968039301820685e+48, identique au bit près |

Même calcul, même constante et même arithmétique ieee 754 : on obtient exactement le même nombre en python, c, rust et go.

## Affirmations de DeepSeek, vérifiées

| affirmation | verdict |
|---|---|
| « environ 36 euros (plus précisément ~35.90 €) » | faux. Son propre programme affiche -4,4e48 : DeepSeek ne l'a pas exécuté. La vraie réponse est environ 0,02 € (0,019992 €, référence `decimal` sur 100 chiffres du TP1) |
| « Valeur exacte : » dans l'affichage | trompeur : c'est la valeur calculée en double, fausse d'environ 50 ordres de grandeur |
| affichage avec `%.2f` | un nombre de 49 chiffres avec 2 décimales : une précision illusoire |
| « e est la constante optimale », « les frais et multiplications se compensent » | à moitié juste, voir plus bas |

Ce qui se passe vraiment : en partant d'une somme s, après n années on a n! × (s - (1/0! + 1/1! + … + 1/(n-1)!)). Seul le départ s = e garde l'argent borné : il tend vers 1 €, donc environ 0,02 € après les derniers frais. Mais e n'est pas représentable exactement en double. L'erreur d'environ 1e-16 sur la valeur de départ est multipliée par environ 50! ≈ 3e64, d'où -4,4e48. DeepSeek ignore complètement ce problème d'arrondi, qui est justement le sujet de l'exercice.

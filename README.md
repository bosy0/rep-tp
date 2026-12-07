# REP : associativité, banquier et variabilité

Deux petits problèmes de calcul flottant, écrits en Python, C et Rust : à quelle fréquence `(x+y)+z == x+(y+z)`, et combien d'argent le banquier rend au bout de 50 ans. Le TP3 fait varier tout ce qui peut changer la réponse à la première question (section « TP3 : variabilité »). Le dépôt calcule les réponses de la même façon sur une machine, dans Docker, avec Nix et dans GitHub Actions.

Nathan Bosy

## Est-ce toujours vrai ?

Non, pas avec des flottants. En Python 3.14, `(0.1 + 0.2) + 0.3` donne `0.6000000000000001` et `0.1 + (0.2 + 0.3)` donne `0.6` : l'égalité est fausse. Avec des entiers Python (précision illimitée), elle est toujours vraie.

## Prérequis

Pour lancer sans conteneur : Python 3.14 avec numpy 2.3.4, gcc, rustc et Go (sur Fedora : `sudo dnf install golang`). Sinon, Docker ou Podman suffit.

## Lancer

Les trois façons de lancer donnent exactement les mêmes réponses. Elles sont affichées à l'écran et écrites dans le dossier donné par `OUTPUT_DIR` (par défaut, la racine du dépôt) :

- `answer_associativity.txt` et `answer_banking.txt` : les programmes du TP1 ;
- `answer_associativity_llm.txt` et `answer_banking_llm.txt` : les programmes écrits par DeepSeek (partie 4).

### Sur sa machine

```bash
pip install -r requirements.txt
./run.sh
```

`run.sh` appelle `build.sh`, qui compile les versions C, Rust et Go dans `build/`, puis lance tous les programmes.

### Avec Docker

```bash
docker build -t rep-tp .
docker run --rm --user "$(id -u):$(id -g)" -v "$(pwd)":/out rep-tp
```

Avec Podman (je suis sur Fedora), pas besoin de `--user`, mais `:Z` est obligatoire sur le volume :

```bash
podman build -t rep-tp .
podman run --rm -v "$(pwd)":/out:Z rep-tp
```

Le `Dockerfile` compile le C dans `gcc:16`, le Rust dans `rust:1.97-slim` et le Go dans `golang:1.26`, puis lance tout dans `python:3.14-slim` avec numpy. Les quatre images sont épinglées par digest.

### Avec Nix

```bash
nix-shell --run ./run.sh
```

`shell.nix` fixe Python, numpy, gcc, rustc et Go à partir d'un commit précis de nixpkgs (`nixpkgs-pin.nix`, branche nixos-26.05). Sans Nix installé, on peut passer par un conteneur :

```bash
podman run --rm -v "$(pwd)":/src:ro,Z -v "$(pwd)":/out:Z docker.io/nixos/nix:2.35.5 \
  sh -c 'cp -r /src /work && cd /work && rm -rf build && OUTPUT_DIR=/out nix-shell --run ./run.sh'
```

### Versions de chaque environnement

| environnement | système | Python | numpy | gcc | rustc | Go |
|---|---|---|---|---|---|---|
| machine de dev | Fedora 44 | 3.14.10 | 2.3.4 | 16.2.1 | 1.97.0 | 1.26.11 |
| Docker | Debian 13 | 3.14.10 | 2.3.4 | 16.2.0 | 1.97.1 | 1.26.10 |
| Nix | nixos-26.05 (dans le conteneur nixos/nix) | 3.14.8 | 2.4.4 | 16.2.0 | 1.95.0 | 1.26.10 |

## Organisation du dépôt

```
python/, c/, rust/   les deux programmes du TP1 dans chaque langage
go/                  les programmes de DeepSeek, copiés tels quels (partie 4)
checks/              petits programmes qui vérifient les affirmations de DeepSeek
boldo/               partie 7 (bonus) : exposé de Sylvie Boldo
build.sh, run.sh     compilation, puis lancement de tout
Dockerfile           image qui calcule les réponses
shell.nix            environnement Nix, nixpkgs épinglé dans nixpkgs-pin.nix
LLM_*.md             prompts, réponses de DeepSeek et vérifications (partie 4, et partie 1 du TP3)
tp3/, fm/, configs/, results/, tp3.ipynb   TP3, détaillé plus bas
```

## GitHub Actions

À chaque push, `.github/workflows/answers.yml` :

1. construit l'image Docker et lance le conteneur ;
2. pousse les quatre fichiers `answer_*.txt` dans le dépôt, seulement s'ils ont changé (commit de `github-actions[bot]`) ;
3. recalcule les réponses avec Nix et échoue si elles diffèrent de celles de Docker, sauf `answer_associativity_llm.txt` qui change à chaque lancement ;
4. construit l'image de `boldo/`, produit `answer_boldo.pdf` et `answer_repl_boldo.pdf` et les pousse (partie 7).

Les fichiers `answer_*` du dépôt sont donc produits par GitHub Actions, pas à la main.

## Choix : associativité

| choix | valeur |
|---|---|
| x, y, z | uniformes dans [0, 1) |
| types | double (64 bits) et float (32 bits), sur les mêmes tirages |
| nombre d'essais | 1 000 000 triplets (x, y, z) |
| générateur | splitmix64 écrit à la main, le même dans les trois langages |
| graine | fixe, 35700 |
| ordre des tirages | 3 tirages par essai : x, puis y, puis z |
| conversion en double | 53 bits de poids fort × 2^-53 (exacte, jamais 1) |
| conversion en float | 24 bits de poids fort × 2^-24 (exacte, jamais 1) |
| test | égalité stricte `==` |
| affichage | pourcentage à 4 décimales et nombre de cas où l'égalité tient |

Le générateur est écrit à la main pour avoir exactement les mêmes nombres en Python, C et Rust : avec les générateurs de chaque langage, on ne pourrait pas comparer les résultats au bit près. En Python, le calcul est vectorisé avec numpy : le k-ième tirage de splitmix64 vaut `mix(graine + k × gamma)`, donc on peut tout calculer d'un coup, sans boucle.

## Choix : banquier

| choix | valeur |
|---|---|
| valeur de départ | constante e du langage : `math.e`, `M_E`, `std::f64::consts::E` (et `std::f32::consts::E` en float) |
| chaque année n, de 1 à 50 | argent = (argent - 1) × n |
| à la fin | argent - 1 (frais de retrait) |
| types | double et float, plus en Python une référence en `Decimal` sur 100 chiffres |
| affichage | 17 chiffres significatifs en double, 9 en float |

## Compilation

- C : `gcc -O2 -Wall`
- Rust : `rustc -O --edition 2021` (niveau d'optimisation 2)
- Go : `go build`, avec `CGO_ENABLED=0` pour avoir des binaires statiques

## Résultats attendus

Machine : Fedora 44 (noyau 7.3.4), Intel i7-1360P, x86_64.

```
== associativity
double: 82.8655 % (828655 / 1000000)
float: 82.7984 % (827984 / 1000000)
== banking
double: -4.3968039301820685e+48
float: -inf
decimal: 1.9992165836667903e-2   (Python seulement)
```

Les trois langages affichent exactement les mêmes lignes. Chaque fichier `answer_*.txt` contient un bloc par langage (`== python`, `== c`, `== rust`). Python affiche aussi à l'écran un avertissement `RuntimeWarning: overflow` pour le banquier en float ; il ne va pas dans les fichiers.

Les programmes sont déterministes (graine fixe) : avoir le même résultat veut dire avoir des fichiers `answer_*.txt` identiques caractère pour caractère (`diff` n'affiche rien).

Banquier : la vraie réponse est environ 0,02 euro (référence en décimal, la même avec 300 chiffres). En double, l'erreur sur e (environ 1e-16) est multipliée par environ 50! (environ 3e64), d'où -4,4e48. En float, l'erreur est plus grande et le résultat dépasse le plus grand float (environ 3,4e38) : il devient `-inf`.

## Reproductibilité

- la graine est fixe : relancer donne exactement les mêmes sorties ;
- Python, C et Rust donnent exactement les mêmes sorties ;
- la machine de dev, Docker et Nix donnent des fichiers de réponses identiques, malgré des versions un peu différentes (tableau plus haut) ;
- le résultat du banquier en double est le même que celui des autres groupes en Python, C et Java (feuille partagée).

## Partie 4 : programmes écrits par un LLM

`go/associativity.go` et `go/banking.go` ont été écrits par DeepSeek à partir de la question brute, sans les choix du TP1, et sont utilisés tels quels. Les prompts, les réponses complètes et l'analyse sont dans `LLM_associativity.md` et `LLM_banking.md`.

| | programmes du TP1 | DeepSeek (Go) |
|---|---|---|
| associativité | 82,8655 % | environ 74,5 %, différent à chaque lancement (pas de graine) |
| banquier | -4,3968039301820685e+48 | -4,3968039301820685e+48, alors que DeepSeek annonce environ 36 € |

L'écart sur l'associativité vient de l'intervalle choisi par DeepSeek, [0, 1000) au lieu de [0, 1) : les tirages du TP1 multipliés par 1000 donnent aussi 74,5 % (`checks/scale.py`). Pour `answer_associativity_llm.txt`, avoir le même résultat veut donc dire trouver 74,5 % à 0,1 point près.

## Partie 7 (bonus) : exposé de Sylvie Boldo

Source : les diapositives de « L'arithmétique des ordinateurs et sa formalisation », Sylvie Boldo, cours de Xavier Leroy au Collège de France, 19 décembre 2019. Le problème du banquier vient de la diapo 54.

```bash
docker build -f boldo/Dockerfile -t rep-boldo .
docker run --rm --user "$(id -u):$(id -g)" -v "$(pwd)":/out rep-boldo
```

Avec Podman : `podman build -f boldo/Dockerfile -t rep-boldo .` puis `podman run --rm -v "$(pwd)":/out:Z rep-boldo`. Sans Docker : `pip install -r boldo/requirements.txt` puis `boldo/run.sh` (gcc sur x86-64, pour les options x87 et FMA).

- `answer_boldo.pdf` (reproduction) : le tableau du banquier de la diapo 55 (les 6 lignes retrouvées aux 6 chiffres affichés), la courbe de P(x) de la diapo 14 (même allure et mêmes extrêmes), l'orientation de 3 points des diapos 16 et 17 (86 % des points de la même couleur que l'image de la diapo, dont les paramètres exacts ne sont pas donnés) et les exemples des diapos 49 et 50.
- `answer_repl_boldo.pdf` (réplication) : les mêmes exemples avec d'autres langages (Python, numpy), d'autres options de compilation (`-O0`, x87 avec `-mfpmath=387`, FMA) et d'autres précisions (long double, décimal de 6 à 40 chiffres).

Cohérent avec l'exposé ? Oui pour le banquier et pour la diapo 50, dont on retrouve les deux valeurs selon les options. Mais certains résultats dépendent de choix que l'exposé ne précise pas : en x87, l'exemple de non-associativité de la diapo 49 ne marche plus, et l'image de la diapo 17 change avec x87 ou FMA.

Les deux PDF sont identiques au bit près d'un lancement à l'autre : pas de date dans le PDF, et les versions Python sont figées dans `boldo/requirements.txt`. Seule la ligne « Environnement » change d'une machine à l'autre.

## TP3 : variabilité

La question reste « à quelle fréquence `(x+y)+z == x+(y+z)` ? », mais on fait varier tout ce qui peut changer la réponse : programme, propriété testée, type, comparaison, intervalle, générateur, graine, nombre de répétitions, options de gcc, architecture et version de Python. L'analyse et les réponses aux questions sont dans `tp3.ipynb`.

### Organisation

```
python/associativity_llm.py   troisième programme, écrit par DeepSeek en Python (partie 1)
LLM_associativity_python.md   son prompt, sa réponse complète et les vérifications
tp3/programs/        templates Jinja2 des 4 programmes : mine.py et mine.c (TP1), llm.go et llm.py (DeepSeek)
tp3/derive.py        remplit un template, compile si besoin, renvoie la commande à lancer
tp3/repetitions.py   exercice 3.1 : plusieurs nombres de répétitions dans une exécution
tp3/cli.py           exercice 3.2 : les 4 programmes avec les mêmes arguments
tp3/generate.py      exercice 3.3 : chaque propriété et chaque type dans les 4 programmes
tp3/sample.py        script d'échantillonnage du cours, copié tel quel
tp3/run.py           lance les échantillons, une ligne de CSV par lancement
tp3/causal.py        expériences qui ne changent qu'un facteur (partie 8)
tp3/Dockerfile       environnement d'exécution, version de Python choisie au build
fm/experiment.uvl    modèle de variabilité
configs/             les 4 programmes de départ (*.csvconf) et les deux échantillons
results/             CSV produits par GitHub Actions, un dossier par environnement
tp3.ipynb            analyse, lit les CSV et n'en produit pas
```

La propriété (partie 2) est aussi sur la branche `distributivite`, où les programmes du TP1 testent `x * (y + z) == x * y + x * z` : 68,9881 % en double au lieu de 82,8655 %.

### Lancer

Il faut Python 3.12 ou 3.14, gcc (testé avec 14.2 dans l'image Docker et 16.2 sur la machine de dev) et Go 1.26.

```bash
pip install -r tp3/requirements.txt flamapy==2.6.0
python tp3/cli.py
python tp3/sample.py fm/experiment.uvl --size 60 --seed 1 --include configs/*.csvconf -o configs/sample.csv
python tp3/sample.py fm/experiment.uvl --pairwise -o configs/pairwise.csv
python tp3/run.py configs/sample.csv configs/pairwise.csv --runs 5 -o /tmp/tp3/results.csv
python tp3/causal.py -o /tmp/tp3/causal.csv
```

Les variantes dérivées sont écrites dans `/tmp/tp3-build/`. Une variante déjà compilée n'est pas refaite : après une modification d'un template, supprimer ce dossier.

Avec Docker, dans l'environnement de la CI :

```bash
docker build -f tp3/Dockerfile -t rep-tp3 .
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/work rep-tp3 python tp3/cli.py
```

Avec Podman : `podman build -f tp3/Dockerfile -t rep-tp3 .` puis `podman run --rm --userns=keep-id -v "$PWD":/work:Z rep-tp3 python tp3/cli.py`. Pour Python 3.12, ajouter au build `--build-arg PYTHON_IMAGE=` suivi de l'image donnée dans `.github/workflows/tp3.yml`.

Pour le notebook : `pip install jupyterlab pandas matplotlib scikit-learn`, puis `jupyter lab tp3.ipynb` depuis la racine du dépôt.

### GitHub Actions

`.github/workflows/tp3.yml` tourne à chaque push sur `main` qui touche `tp3/`, `fm/` ou `configs/*.csvconf`, ou à la main (onglet Actions) :

1. `sample` régénère les deux échantillons ;
2. `run` est une matrice de 4 tâches, `ubuntu-24.04` et `ubuntu-24.04-arm`, Python 3.12 et 3.14 : chaque tâche construit l'image avec sa version de Python, lance chaque configuration 5 fois, puis `causal.py` ;
3. `commit` pousse les échantillons et `results/` dans le dépôt (commit de `github-actions[bot]`).

Relancé sur le même commit, le workflow redonne les mêmes échantillons et exactement les mêmes nombres pour toutes les configurations à graine fixe. Seules les configurations à graine horloge changent, et chacune se rejoue avec la commande notée dans le CSV.

### Ce qui change la réponse

Le détail est dans `tp3.ipynb`. En bref :

- Python 3.12 et 3.14 donnent exactement les mêmes nombres ;
- à générateur et arguments égaux, les quatre programmes aussi ;
- l'architecture compte pour le C et le Go : sur arm, gcc et Go fusionnent `a * b + c` en FMA par défaut, ce qui change la distributivité et le passage à l'intervalle `a + (b - a) * u`. Avec `-ffp-contract=off`, arm redonne les nombres de x86 ;
- le 82,87 % du TP1 vient de la conversion des tirages en multiples de 2^-53, le 74,5 % du Go de DeepSeek de `rand.Float64`, qui garde tous les bits près de 0.

### Choix

- Chaque ligne du CSV contient les facteurs, le numéro du lancement, la graine vraiment utilisée (y compris quand elle vient de l'horloge), la réponse, la commande pour relancer la variante, et l'environnement : architecture, système, versions de Python, numpy, gcc et Go, image du runner, commit.
- `Arch` et `PythonVersion` sont dans le modèle, mais `run.py` ne les prend pas dans l'échantillon : chaque configuration tourne dans les 4 environnements, sauf X87 et FMA sur arm. On compare ainsi x86 et arm sur la même configuration.
- Les templates de DeepSeek gardent sa boucle et ses noms de variables. Sans argument, ils refont ses choix (intervalle, nombre d'essais, pas de graine) et redonnent ses réponses.
- La tolérance est celle de `math.isclose` par défaut (tolérance relative 1e-9), calculée en double dans les 4 programmes.
- En C, la comparaison exacte est écrite directement dans le `if`, sans variable intermédiaire, pour que le calcul x87 garde ses 80 bits jusqu'à la comparaison.
- Au TP2, l'écart de DeepSeek en Go était attribué à l'intervalle [0, 1000). C'est incomplet : `rand.Float64` donne déjà 74,5 % sur [0, 1), parce qu'il garde tous les bits près de 0 là où nos tirages sont des multiples de 2^-53 (expérience `granularity` de `causal.py`).

## Limites

- `answer_associativity_llm.txt` change à chaque lancement, puisque le programme de DeepSeek n'a pas de graine : il n'est pas comparé entre Docker et Nix.
- La reproduction de l'orientation (diapo 17) est seulement partielle : aucun réglage essayé ne donne exactement l'image de l'exposé.
- `boldo/` suppose un processeur x86-64 : les options x87 et `-mfma` n'existent pas sur ARM.
- TP3 : gcc vient des paquets Debian de l'image Python et n'est pas épinglé ; sa version est écrite dans chaque ligne du CSV.
- TP3 : un seul type de runner par architecture, et que du Linux.
- TP3 : le tirage uniforme de `sample.py` donne surtout du C (65 % des configurations valides), l'échantillon pairwise compense en partie.
- TP3 : sur arm, `-ffast-math` met `x * (1 / x) == 1` à 100 % alors que x86 reste autour de 85 %, avec le même gcc. Sans doute une simplification de gcc, mais l'assembleur arm n'a pas été regardé.

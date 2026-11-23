# réplication : mêmes exemples, en changeant langage, options de compilation et précision
# -> answer_repl_boldo.pdf
import math
from decimal import Decimal

import matplotlib.pyplot as plt
import numpy as np

from common import (XS, bank_decimal, environment, grid, show_grid, run, open_pdf,
                    table_page, text_page, poly_decimal, poly_exact, poly_horner)


def bank_numpy(t):
    a = t(math.e)
    with np.errstate(over="ignore"):
        for n in range(1, 51):
            a = (a - t(1)) * t(n)
        return a - t(1)


def orient_numpy():
    # même grille que orient.c, en numpy float32
    ulp = np.float32(2.0**-23)
    i = (np.arange(65) - 32).astype(np.float32)
    px = (np.float32(1.5) + i * ulp)[None, :]
    py = (np.float32(1.5) + i[::-1] * ulp)[:, None]
    q, r = np.float32(8.1), np.float32(12.1)
    det = (q - px) * (r - py) - (q - py) * (r - px)
    return np.sign(det).astype(int)


def main():
    lines = lambda b: [l.split(": ")[1] for l in run(b).splitlines()]
    sse_d, sse_f = lines("banking_sse")
    x87_d, x87_f = lines("banking_x87")
    long_d = run("banking_long").strip()
    prec = {v: run(f"precision_{v}").strip() for v in ("sse", "x87")}
    assoc = {v: dict(l.split(" ", 1) for l in run(f"assoc_{v}").splitlines()) for v in ("sse", "x87")}

    with open_pdf("answer_repl_boldo.pdf") as pdf:
        text_page(pdf, "Réplication : L'arithmétique des ordinateurs et sa formalisation", [
            "Mêmes exemples que answer_boldo.pdf, mais en changeant ce que l'exposé ne fixe pas :",
            "le langage (c, python, numpy), les options de compilation (-O0, -mfpmath=387 pour",
            "calculer en 80 bits avec le x87, -mfma pour fusionner multiplication et addition),",
            "la précision (float, double, long double, décimal de 6 à 40 chiffres).",
            "",
            "Est-ce cohérent avec l'exposé ?",
            "- banquier : oui. Le résultat ne dépend que de l'erreur sur e et des arrondis, multipliés",
            "  par environ 50!. Changer la précision change le résultat, et même son signe",
            "  (long double : positif). Le c en x87 donne une valeur double différente de celle en sse.",
            "- orientation : le calcul en float donne bien des blocs au lieu d'une diagonale, comme",
            "  dans l'exposé, mais leur dessin dépend des options : -O0 et numpy donnent la même image",
            "  que gcc -O2, alors que x87 et fma donnent des images différentes (fma : aucun point aligné).",
            "- diapo 50 : confirmée, sse donne 1 + 2^-52 et x87 donne 1.",
            "- diapo 49 : l'exemple ne marche qu'en sse ; en x87, (delta + 1) - 1 vaut delta.",
            "- diapo 14 : la forme de la courbe dépend de l'ordre des calculs et du nombre de chiffres.",
            "",
            "Les résultats d'une machine ne valent donc que pour un langage, un compilateur, des",
            "options et un processeur donnés, ce qui va dans le sens de la conclusion de l'exposé :",
            "garder un oeil critique sur les réponses fournies.",
            "",
            "Environnement : " + environment(),
        ])

        table_page(pdf, "Banquier : autres langages, options et précisions", ["calcul", "résultat", "exposé"], [
            ["c double, gcc -O2 (sse)", sse_d, "-4,396 80e48"],
            ["c double, gcc -O2 -mfpmath=387 (x87)", x87_d, ""],
            ["c long double (80 bits, expl(1))", long_d, ""],
            ["python float (double)", f"{bank_numpy(float):.16e}", ""],
            ["c float, sse", sse_f, "-inf"],
            ["c float, x87", x87_f, ""],
            ["numpy float32", f"{float(bank_numpy(np.float32))}", ""],
            ["rust et go (deepseek)", "voir answer_banking*.txt : même valeur que c sse", ""],
        ], "En double, python, c (sse), rust et go donnent le même nombre au bit près.\n"
           "Le x87 donne une autre valeur double (calculs intermédiaires en 80 bits).\n"
           "En long double, le résultat est environ 2 000 fois plus petit et de signe opposé : +2,06e45.")

        fig, ax = plt.subplots(figsize=(11.69, 8.27))
        digits = list(range(6, 41))
        values = [bank_decimal(p) for p in digits]
        for p, v in zip(digits, values):
            ax.plot(p, float(abs(v).log10()), "o", color="#0000e0" if v > 0 else "#e00000")
        ax.plot(digits, [math.log10(math.factorial(50)) - p for p in digits], "k:", lw=0.8, label="50! x 10^-p")
        ax.plot([], [], "o", color="#0000e0", label="résultat positif")
        ax.plot([], [], "o", color="#e00000", label="résultat négatif")
        ax.set_xlabel("nombre de chiffres décimaux p")
        ax.set_ylabel("log10 |résultat|")
        ax.legend()
        ax.set_title("Banquier en décimal, de 6 à 40 chiffres", loc="left")
        fig.text(0.06, 0.02, "La taille du résultat suit 50! x 10^-p et son signe dépend du sens de l'arrondi de e : le « Hein ? »\n"
                 "de Maple 20 chiffres (positif) n'a rien de surprenant. Il faut environ 70 chiffres pour retrouver 0,02 (66 chiffres donnent encore -0,1).", fontsize=9)
        pdf.savefig(fig)
        plt.close(fig)

        ref = grid("orient_float_sse")
        variants = [
            ("c float, gcc -O2 (sse)", ref),
            ("c float, gcc -O0", grid("orient_float_O0")),
            ("python numpy float32", orient_numpy()),
            ("c float, -mfpmath=387 (x87)", grid("orient_float_x87")),
            ("c float, -mfma -ffp-contract=fast", grid("orient_float_fma")),
            ("c double, gcc -O2 (grille en ulp double)", grid("orient_double_sse")),
        ]
        fig, axs = plt.subplots(2, 3, figsize=(11.69, 8.27))
        for ax, (name, g) in zip(axs.flat, variants):
            same = "identique à sse" if np.array_equal(g, ref) else "différente de sse"
            show_grid(ax, g, f"{name}\n{same}, alignés : {np.count_nonzero(g == 0)}")
        fig.suptitle("Orientation de 3 points : même programme, autres langages et options", fontsize=12)
        pdf.savefig(fig)
        plt.close(fig)

        table_page(pdf, "Diapos 49 et 50 : sse ou x87", ["exemple", "exposé", "sse (défaut)", "x87 (-mfpmath=387)"], [
            ["diapo 49 : (delta + 1) - 1, double", "0", assoc["sse"]["double"].split()[0], assoc["x87"]["double"].split()[0]],
            ["diapo 49 : delta + (1 - 1), double", "delta", assoc["sse"]["double"].split()[1], assoc["x87"]["double"].split()[1]],
            ["diapo 49 : (delta + 1) - 1, float", "", assoc["sse"]["float"].split()[0], assoc["x87"]["float"].split()[0]],
            ["diapo 50 : z = 1 + (2^-53 + 2^-64)", "1 + 2^-52 ou 1", prec["sse"], prec["x87"]],
        ], "Diapo 50 : les deux valeurs annoncées sont retrouvées, selon les options de compilation.\n"
           "Diapo 49 : en x87, delta + 1 est gardé sur 64 bits de mantisse, sans arrondi : l'exemple ne marche plus.")

        fig, axs = plt.subplots(2, 2, figsize=(11.69, 8.27))
        xs = [float(x) for x in XS]
        exact = [float(poly_exact(x)) for x in XS]
        xd = np.array(xs)
        pd = xd * xd * xd - 9.3 * (xd * xd) + 28.8 * xd - 29.8
        curves = [
            ("base 10, 3 chiffres, de gauche à droite (reproduction)", [float(poly_decimal(x, 3)) for x in XS]),
            ("base 10, 3 chiffres, horner", [float(poly_horner(x, 3)) for x in XS]),
            ("base 10, 4 chiffres, de gauche à droite", [float(poly_decimal(x, 4)) for x in XS]),
            (f"double, de gauche à droite (écart max {np.max(np.abs(pd - exact)):.1e})", list(pd)),
        ]
        for ax, (name, ys) in zip(axs.flat, curves):
            ax.plot(xs, ys, "r-", lw=0.7)
            ax.plot(xs, exact, "g-", lw=0.7)
            ax.set_ylim(-0.8, 1.2)
            ax.set_title(name, fontsize=9)
        fig.suptitle("Diapo 14 : P(x) selon la précision et l'ordre des calculs", fontsize=12)
        pdf.savefig(fig)
        plt.close(fig)


if __name__ == "__main__":
    main()

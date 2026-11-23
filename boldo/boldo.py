# reproduction d'une partie de l'exposé de sylvie boldo -> answer_boldo.pdf
from decimal import Decimal

import matplotlib.pyplot as plt

from common import (XS, bank_decimal, environment, grid, exact_grid, show_grid,
                    run, open_pdf, table_page, text_page, poly_decimal, poly_exact)


def main():
    double, flt = [l.split(": ")[1] for l in run("banking_sse").splitlines()]
    precision = run("precision_sse").strip()
    assoc = dict(l.split(" ", 1) for l in run("assoc_sse").splitlines())

    with open_pdf("answer_boldo.pdf") as pdf:
        text_page(pdf, "Reproduction : L'arithmétique des ordinateurs et sa formalisation", [
            "Sylvie Boldo, cours de Xavier Leroy au Collège de France, 19 décembre 2019.",
            "Source : les diapositives de l'exposé (pdf, 55 diapositives).",
            "",
            "Ce qui est reproduit :",
            "- diapo 55 : le tableau du banquier (toutes les lignes) ;",
            "- diapo 14 : la courbe de P(x) = x^3 - 9,3x^2 + 28,8x - 29,8 calculée et exacte ;",
            "- diapos 16 et 17 : l'orientation de 3 points, calcul exact et calcul en float ;",
            "- diapo 49 : l'exemple de non-associativité delta + 1 + (-1) ;",
            "- diapo 50 : l'exemple de précision intermédiaire en c.",
            "",
            "Programmes : dossier boldo/ du dépôt, compilés avec gcc -O2 (options par défaut,",
            "calcul flottant en sse sur x86-64).",
            "",
            "Environnement : " + environment(),
        ])

        e = lambda v: f"{Decimal(v):.5e}"
        table_page(pdf, "Diapo 55 : combien ?", ["machine (exposé)", "valeur de l'exposé", "notre calcul", "comment"], [
            ["HP-48S", "+2,903 83e52", e(bank_decimal(12)), "décimal, 12 chiffres"],
            ["C (format double)", "-4,396 80e48", e(double), "c/banking.c, gcc -O2"],
            ["C (format float)", "-inf", flt, "c/banking.c, gcc -O2"],
            ["Maple (10 chiffres)", "-1,396 14e55", e(bank_decimal(10)), "décimal, 10 chiffres"],
            ["Maple (20 chiffres)", "+1,207 82e45", e(bank_decimal(20)), "décimal, 20 chiffres"],
            ["valeur exacte", "environ 0,02", e(bank_decimal(100)), "décimal, 100 chiffres"],
        ], "Les six lignes sont reproduites : mêmes valeurs aux 6 chiffres affichés par l'exposé.\n"
           "Maple et la HP-48S calculent en décimal : on les imite avec le module decimal de python,\n"
           "e et chaque opération étant arrondis au nombre de chiffres de la machine.")

        fig, ax = plt.subplots(figsize=(11.69, 8.27))
        xs = [float(x) for x in XS]
        ax.plot(xs, [float(poly_decimal(x, 3)) for x in XS], "r-", lw=0.8, label="valeurs calculées (base 10, 3 chiffres)")
        ax.plot(xs, [float(poly_exact(x)) for x in XS], "g-", lw=0.8, label="valeurs exactes")
        ax.axhline(0, color="gray", lw=0.4, ls=":")
        ax.set_xlim(2.8, 4)
        ax.set_ylim(-0.8, 1.2)
        ax.legend(loc="upper right")
        ax.set_title("Diapo 14 : P(x) = x^3 - 9,3x^2 + 28,8x - 29,8, x de 2,80 à 4,00 par pas de 0,01", loc="left")
        fig.text(0.06, 0.02, "L'exposé ne dit pas comment P est calculé. Ici : base 10 sur 3 chiffres (comme les diapos 11 à 13),\n"
                 "de gauche à droite, chaque opération arrondie. Même allure et mêmes extrêmes (-0,8 et 1,1) que la diapo,\n"
                 "mais on ne peut pas vérifier point par point.", fontsize=9)
        pdf.savefig(fig)
        plt.close(fig)

        fig, axs = plt.subplots(1, 2, figsize=(11.69, 6.5))
        show_grid(axs[0], exact_grid(), "diapo 16 : calcul exact")
        show_grid(axs[1], grid("orient_float_sse"), "diapo 17 : calcul en float (gcc -O2)")
        fig.suptitle("Orientation de p, q = (8,1 ; 8,1), r = (12,1 ; 12,1), p sur 65 x 65 float autour de (1,5 ; 1,5)", fontsize=11)
        fig.text(0.06, 0.04, "bleu : orienté dans le sens direct, vert : aligné, rouge : orienté dans le sens indirect.\n"
                 "Comme sur la diapo 17, le calcul en float donne des blocs au lieu d'une diagonale nette. L'image de la diapo fait\n"
                 "65 x 65 pixels : ici 65 x 65 float consécutifs centrés sur 1,5. Comparée à l'image extraite du pdf de l'exposé,\n"
                 "86 % des points ont la même couleur (957 alignés contre 967). L'exposé ne donne pas les paramètres exacts\n"
                 "de la grille, et aucun décalage essayé ne donne une image identique (88,8 % au mieux) : reproduction partielle.", fontsize=9)
        pdf.savefig(fig)
        plt.close(fig)

        table_page(pdf, "Diapos 49 et 50 : associativité et précision intermédiaire", ["exemple", "exposé", "notre calcul (gcc -O2)"], [
            ["diapo 49 : (delta + 1) - 1, delta = 2^-53", "0", assoc["double"].split()[0]],
            ["diapo 49 : delta + (1 - 1), delta = 2^-53", "delta = 0x1p-53", assoc["double"].split()[1]],
            ["diapo 50 : z = 1 + (2^-53 + 2^-64)", "1 + 2^-52 (binary64) ou 1 (binary80)", precision],
        ], "Avec les options par défaut (sse), on obtient bien la non-associativité de la diapo 49,\n"
           "et la valeur 1 + 2^-52 de la diapo 50 (0x1.0000000000001p+0). L'autre valeur, 1, demande\n"
           "un calcul en 80 bits : voir answer_repl_boldo.pdf.")


if __name__ == "__main__":
    main()

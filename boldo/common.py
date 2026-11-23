# ce qui sert aux deux pdf
import os
import platform
import subprocess
from decimal import Context, Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import ListedColormap

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
OUT_DIR = Path(os.environ.get("OUTPUT_DIR", HERE.parent))

# couleurs de l'exposé : rouge négatif, vert aligné, bleu positif
COLORS = ListedColormap(["#e00000", "#008000", "#0000e0"])


def run(binary):
    return subprocess.run([str(BUILD / binary)], capture_output=True, text=True, check=True).stdout


def grid(binary):
    # sortie de orient.c -> tableau de -1, 0, 1
    lines = run(binary).split()
    return np.array([["-0+".index(c) - 1 for c in l] for l in lines])


def exact_grid(n=65):
    # det = (py - px)(rx - qx), donc son signe est celui de j - i
    i = np.arange(n) - n // 2
    j = i[::-1]
    return np.sign(j[:, None] - i[None, :])


def show_grid(ax, g, title):
    ax.imshow(g + 1, cmap=COLORS, vmin=0, vmax=2, interpolation="nearest")
    ax.set_title(title, fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])


def bank_decimal(digits):
    # e et chaque opération arrondis à `digits` chiffres
    c = Context(prec=digits)
    a = c.exp(Decimal(1))
    for n in range(1, 51):
        a = c.multiply(c.subtract(a, 1), n)
    return c.subtract(a, 1)


def poly_decimal(x, digits):
    # p(x) = x^3 - 9.3x^2 + 28.8x - 29.8, de gauche à droite, chaque opération arrondie
    c = Context(prec=digits)
    m, a, s = c.multiply, c.add, c.subtract
    x3 = m(m(x, x), x)
    return s(a(s(x3, m(Decimal("9.3"), m(x, x))), m(Decimal("28.8"), x)), Decimal("29.8"))


def poly_horner(x, digits):
    c = Context(prec=digits)
    r = c.subtract(x, Decimal("9.3"))
    r = c.add(c.multiply(r, x), Decimal("28.8"))
    return c.subtract(c.multiply(r, x), Decimal("29.8"))


def poly_exact(x):
    return x**3 - Decimal("9.3") * x**2 + Decimal("28.8") * x - Decimal("29.8")


XS = [Decimal(280 + i) / 100 for i in range(121)]


def environment():
    gcc = (BUILD / "versions.txt").read_text().strip()
    return (f"{platform.machine()}, python {platform.python_version()}, numpy {np.__version__}, "
            f"matplotlib {matplotlib.__version__}, {gcc}")


def text_page(pdf, title, lines):
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.08, 0.94, title, fontsize=15, weight="bold", va="top", wrap=True)
    y = 0.88
    for l in lines:
        fig.text(0.08, y, l, fontsize=10, va="top", wrap=True)
        y -= 0.022 * (1 + l.count("\n")) + (0.012 if l == "" else 0)
    pdf.savefig(fig)
    plt.close(fig)


def table_page(pdf, title, headers, lines, note=""):
    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    ax.axis("off")
    ax.set_title(title, fontsize=14, weight="bold", loc="left")
    t = ax.table(cellText=lines, colLabels=headers, loc="upper center", cellLoc="left")
    t.auto_set_font_size(False)
    t.set_fontsize(10)
    t.scale(1, 1.8)
    t.auto_set_column_width(list(range(len(headers))))
    if note:
        fig.text(0.06, 0.08, note, fontsize=10, va="bottom", wrap=True)
    pdf.savefig(fig)
    plt.close(fig)


def open_pdf(name):
    # sans date de création : deux lancements donnent le même fichier
    return PdfPages(OUT_DIR / name, metadata={"CreationDate": None})


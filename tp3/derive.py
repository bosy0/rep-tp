# dérive une variante : remplit le template du programme, compile si besoin,
# et renvoie la commande à lancer (sans les arguments de la ligne de commande)
import subprocess
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

HERE = Path(__file__).resolve().parent
BUILD = Path("/tmp/tp3-build")

PROGRAMS = {
    "mine_python": "mine.py.jinja",
    "mine_c": "mine.c.jinja",
    "llm_go": "llm.go.jinja",
    "llm_python": "llm.py.jinja",
}

# (gauche, droite), la même syntaxe marche en python, c et go
PROPERTIES = {
    "assoc_add": ("(x + y) + z", "x + (y + z)"),
    "assoc_mul": ("(x * y) * z", "x * (y * z)"),
    "distrib": ("x * (y + z)", "x * y + x * z"),
    "inverse": ("x * (1 / x)", "1"),
}

CFLAGS = {
    "O2": ["-O2"],
    "O0": ["-O0"],
    "fastmath": ["-O2", "-ffast-math"],
    "nocontract": ["-O2", "-ffp-contract=off"],
    "x87": ["-O2", "-mfpmath=387"],
    "fma": ["-O2", "-mfma", "-ffp-contract=fast"],
}

env = Environment(loader=FileSystemLoader(HERE / "programs"), trim_blocks=True, lstrip_blocks=True,
                  keep_trailing_newline=True)


def derive(program, prop, type_, comparison, cflags="O2"):
    lhs, rhs = PROPERTIES[prop]
    name = f"{program}_{prop}_{type_}_{comparison}"
    if program == "mine_c":
        name += f"_{cflags}"
    src = BUILD / (name + Path(PROGRAMS[program]).suffixes[0])
    exe = BUILD / name

    # une variante déjà dérivée n'est pas refaite
    target = src if src.suffix == ".py" else exe
    if not target.exists():
        BUILD.mkdir(parents=True, exist_ok=True)
        code = env.get_template(PROGRAMS[program]).render(
            property=prop, type=type_, comparison=comparison, lhs=lhs, rhs=rhs)
        src.write_text(code)
        if program == "mine_c":
            subprocess.run(["gcc", *CFLAGS[cflags], "-o", exe, src, "-lm"], check=True)
        elif program == "llm_go":
            subprocess.run(["go", "build", "-o", exe, src], check=True)

    if src.suffix == ".py":
        return [sys.executable, str(src)]
    return [str(exe)]

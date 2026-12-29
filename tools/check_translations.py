"""Confere as traduções em inglês (app/i18n_en.py).

Uso: python tools/check_translations.py

- Textos marcados com _() no código que não têm inglês.
- Entradas do dicionário que ninguém usa mais.
- Placeholders {} diferentes entre o português e o inglês.
"""
import ast
import pathlib
import re
import string
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.i18n_en import EN  # noqa: E402

FIELDS = string.Formatter()


def placeholders(text):
    try:
        return sorted(f or "" for _lit, f, _spec, _conv in FIELDS.parse(text) if f is not None)
    except ValueError:
        return ["<inválido>"]


def main():
    marked = {}
    for f in sorted((ROOT / "app").rglob("*.py")):
        tree = ast.parse(f.read_text("utf-8"))
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("_", "plural"):
                args = n.args if n.func.id == "_" else n.args[1:3]
                for a in args:
                    if isinstance(a, ast.Constant) and isinstance(a.value, str):
                        marked.setdefault(a.value, "{}:{}".format(f.relative_to(ROOT), n.lineno))
    problems = 0
    for text, where in sorted(marked.items(), key=lambda kv: kv[1]):
        if text not in EN:
            problems += 1
            print("SEM INGLÊS  {}  {!r}".format(where, text[:70]))
    for text, en in EN.items():
        if text not in marked:
            problems += 1
            print("SEM USO     {!r}".format(text[:70]))
        elif placeholders(text) != placeholders(en):
            problems += 1
            print("PLACEHOLDER {!r} -> {!r}".format(text[:50], en[:50]))
    print("{} textos marcados, {} traduções, {} problema(s).".format(len(marked), len(EN), problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

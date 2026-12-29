"""Confere se todo texto do app de Mac (L("...")) tem tradução em mac/Sources/Strings.swift."""
import glob
import json
import os
import re
import sys

SRC = os.path.join(os.path.dirname(__file__), "..", "mac", "Sources")
STR = r'"((?:[^"\\]|\\.)*)"'
used = set()
for path in glob.glob(os.path.join(SRC, "*.swift")):
    if path.endswith(("Strings.swift", "Tests.swift")):
        continue
    text = open(path, encoding="utf-8").read()
    used |= set(re.findall(r"\bL\(" + STR, text))
    used |= set(re.findall(r'\("(?:mount|backup|copy|verify)", ' + STR, text))
    used |= set(re.findall(r"restartNote = " + STR, text))
table = open(os.path.join(SRC, "Strings.swift"), encoding="utf-8").read()
have = {json.loads('"%s"' % a): json.loads('"%s"' % b) for a, b in re.findall(STR + ": " + STR, table)}
problems = ["sem tradução: " + t for t in sorted(used - set(have))]
problems += ["sobrando: " + t for t in sorted(set(have) - used)]
problems += ["marcadores diferentes: " + a for a, b in have.items() if a.count("{}") != b.count("{}")]
print("\n".join(problems))
print("{} textos, {} traduções, {} problemas".format(len(used), len(have), len(problems)))
sys.exit(bool(problems))

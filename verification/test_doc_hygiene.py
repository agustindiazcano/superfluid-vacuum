"""Documentation hygiene: keep underived coincidences and quarantined branches
out of the main documents of the VSV program.

Scope: README.md, plans/*.md, M00/*.tex.

Rules
-----
1. Hard-banned anywhere in scope: coincidences tagged as underived
   (117 MeV, pion mass, golden ratio / KAM closures).
2. Quarantined branches (M04, M05) may not be cited in README.md or M00/*.tex.
3. The MOND relation g_sat/(c H0) may appear only in a footnote
   (Markdown ``[^...]:`` definition line or inside a LaTeX ``\\footnote{...}``).
"""
import glob
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BANNED = [
    (re.compile(r"117\s*(\\,)?\s*MeV", re.I), "underived 117 MeV coincidence"),
    (re.compile(r"\bpi[oó]n(es|s)?\b", re.I), "pion-mass analogy"),
    (re.compile(r"golden[- ]ratio|raz[oó]n [aá]urea|proporci[oó]n [aá]urea", re.I), "golden-ratio closure"),
]
QUARANTINED = re.compile(r"\bM0?[45]\b")
CH0 = re.compile(r"g_\{?\\?(mathrm\{)?sat\}?\}?\s*/\s*\(?\s*c\s*H_?\{?0\}?|g_sat\s*/\s*\(?c\s*H", re.I)


def scope_files():
    files = [os.path.join(ROOT, "README.md")]
    files += sorted(glob.glob(os.path.join(ROOT, "plans", "*.md")))
    files += sorted(glob.glob(os.path.join(ROOT, "M00", "*.tex")))
    return [f for f in files if os.path.exists(f)]


def _in_latex_footnote(text, pos):
    start = text.rfind("\\footnote{", 0, pos)
    if start < 0:
        return False
    depth = 0
    for ch in text[start + len("\\footnote"):pos]:
        depth += ch == "{"
        depth -= ch == "}"
    return depth > 0


def violations():
    out = []
    for fp in scope_files():
        rel = os.path.relpath(fp, ROOT).replace("\\", "/")
        text = open(fp, encoding="utf-8", errors="ignore").read()
        for lineno, line in enumerate(text.splitlines(), 1):
            for rx, why in BANNED:
                if rx.search(line):
                    out.append(f"{rel}:{lineno}: {why}")
            if (rel == "README.md" or rel.startswith("M00/")) and QUARANTINED.search(line):
                out.append(f"{rel}:{lineno}: cites quarantined branch M04/M05")
        for m in CH0.finditer(text):
            line_start = text.rfind("\n", 0, m.start()) + 1
            line = text[line_start:text.find("\n", m.start())]
            if fp.endswith(".md") and line.lstrip().startswith("[^"):
                continue
            if fp.endswith(".tex") and _in_latex_footnote(text, m.start()):
                continue
            lineno = text.count("\n", 0, m.start()) + 1
            out.append(f"{rel}:{lineno}: g_sat/(cH0) outside a footnote")
    return out


def test_main_documents_free_of_underived_coincidences():
    v = violations()
    assert not v, "Doc hygiene violations:\n" + "\n".join(v)


def test_quarantine_folder_documented():
    assert os.path.exists(os.path.join(ROOT, "exploratory", "disconnected_branches", "README.md"))


if __name__ == "__main__":
    for line in violations() or ["OK: no violations"]:
        print(line)

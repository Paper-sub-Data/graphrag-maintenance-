"""ESWC-1: derive the LNCS single-column tables from the tables that make_assets.py generates.

Pure text transformation of the generated files (default: ../tables), so every value is the generated value:
only row labels and headers are shortened, columns are re-arranged and, where the cut list allows it, rows or
columns are left out (the full tables stay in the artifact's technical report). check_eswc.py re-runs this
script on a fresh make_assets.py output and verifies that every number of an ESWC table occurs in its source.
usage: python make_eswc_tables.py [src_tables_dir] [out_dir]
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "tables"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "tables"
OUT.mkdir(exist_ok=True)


def rows(text):
    """data rows of a generated tabular: list of (label, [cells]) in order; group headers kept as ('#group', name)."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        m = re.match(r"\\multicolumn\{\d+\}\{l\}\{\\emph\{([^}]*)\}([^}]*)\}\\\\", line)
        if m:
            out.append(("#group", m.group(1)))
            continue
        if "&" not in line or line.startswith(("Maintainer", "batch", " &", "&")):
            continue
        cells = [c.strip() for c in line.rstrip("\\").rstrip().rstrip("\\").split("&")]
        out.append((cells[0], cells[1:]))
    return out


def replace_all(s, subs):
    for a, b in subs:
        assert a in s, a
        s = s.replace(a, b)
    return s


# ---------------------------------------------------------------- hier (VLDB Table 2): all rows and columns
NAMES_H = [("Full re-index (fresh ids)", "Re-index (fresh ids)"), ("Re-index + id matching", "Re-index + matching"),
           ("Warm-start hierarchical Leiden", "Warm start + matching"), ("GraphRAG incremental update", "GraphRAG update"),
           ("Zep-style attach", "Zep-style attach"), ("Hier.\\ frontier-restr.\\ (ours)", "Hier.\\ frontier (ours)")]
t = (SRC / "hier.tex").read_text()
t = replace_all(t, NAMES_H)
t = replace_all(t, [
    ("\\begin{tabular}{l c c c c c c c c r}", "\\begin{tabular}{@{}l c c c c c c c c r@{}}"),
    (" & \\multicolumn{4}{c}{report tokens per update (rel.\\ to re-index)} & & & & & \\\\",
     " & \\multicolumn{4}{c}{tokens per update} & \\multicolumn{2}{c}{modularity} & \\multicolumn{2}{c}{coverage} & \\\\"),
    ("\\cmidrule(lr){2-5}", "\\cmidrule(lr){2-5}\\cmidrule(lr){6-7}\\cmidrule(lr){8-9}"),
    ("Maintainer & $\\tau{=}0.9$ & $0.7$ & $0.5$ & never & $Q_\\mathrm{leaf}$ & $Q_\\mathrm{top}$ & cov. & content cov.\\ (never) & reports\\\\",
     "Maintainer & $\\tau{=}0.9$ & $0.7$ & $0.5$ & never & leaf & top & all & content & reports\\\\"),
    ("\\emph{LLM entity graph} (5 update orders)", "\\emph{LLM entity graph} (5 orders)"),
    ("\\emph{Wikidata films} (5 update orders)", "\\emph{Wikidata films} (5 orders)"),
])
(OUT / "hier.tex").write_text(t)

# ---------------------------------------------------------------- stability (VLDB Table 3): selected rows/cols
# cut list item 3: consensus and k-core details move to the technical report; kept: Leiden, the strongest
# consensus, soft consensus, consensus leaves + Leiden, one k-core variant of the authors' code.
KEEP_S = ["GraphRAG Leiden", "Consensus{,} 100 runs", "Soft consensus{,} 100", "Cons.\\ leaves + Leiden",
          "k-core{,} authors' RkH"]
LAB_S = {"GraphRAG Leiden": "GraphRAG Leiden", "Consensus{,} 100 runs": "Consensus, 100 runs",
         "Soft consensus{,} 100": "Soft consensus, 100", "Cons.\\ leaves + Leiden": "Cons.\\ leaves + Leiden",
         "k-core{,} authors' RkH": "k-core (authors', RkH)"}
# source columns: repr, 0.1% del, last upd, stream, levels, top, largest, Qleaf, Qtop, cov, reports
COLS_S = [1, 2, 3, 5, 6, 7, 8]          # 0.1% del, last upd, stream, top, largest, Qleaf, Qtop
out = ["\\begin{tabular}{@{}l c c c r r c c@{}}", "\\toprule",
       " & \\multicolumn{2}{c}{rewritten} & & \\multicolumn{2}{c}{top level} & & \\\\",
       "\\cmidrule(lr){2-3}\\cmidrule(lr){5-6}",
       "Clustering & 0.1\\% del. & last upd. & stream & comm. & largest & $Q_\\mathrm{leaf}$ & $Q_\\mathrm{top}$\\\\",
       "\\midrule"]
for lab, cells in rows((SRC / "stability.tex").read_text()):
    if lab == "#group":
        if not out[-1] == "\\midrule":
            out.append("\\midrule")
        out.append(f"\\multicolumn{{8}}{{l}}{{\\emph{{{cells}}}}}\\\\")
    elif lab in KEEP_S:
        out.append(LAB_S[lab] + " & " + " & ".join(cells[i] for i in COLS_S) + " \\\\")
out += ["\\bottomrule", "\\end{tabular}"]
(OUT / "stability.tex").write_text("\n".join(out) + "\n")

# ---------------------------------------------------------------- batch (VLDB Table 4): unchanged values
t = (SRC / "batch.tex").read_text()
t = replace_all(t, [("\\begin{tabular}{l r c c c c c c c}", "\\begin{tabular}{@{}l r c c c c c c c@{}}"),
                    ("re-cl.\\,+\\,match", "re-cl.")])
(OUT / "batch.tex").write_text(t)

# ---------------------------------------------------------------- token-level score (VLDB Table 5)
NAMES_T = [("Warm-start + rollback", "Warm + rollback"), ("Frontier-restr.\\ + rollback", "Frontier + rollback"),
           ("Warm-start Leiden", "Warm start"), ("Frontier-restr.\\ Leiden (ours)", "Frontier (ours)"),
           ("DF Leiden (Sahu's code)", "DF Leiden (Sahu)"), ("Recompute Leiden", "Recompute"),
           ("GraphRAG update (delta)", "GraphRAG delta")]
t = (SRC / "tokenmetric.tex").read_text()
t = replace_all(t, NAMES_T + [("\\begin{tabular}{l c c c c c c c }", "\\begin{tabular}{@{}l c c c c c c c@{}}")])
(OUT / "tokenmetric.tex").write_text(t)

# ---------------------------------------------------------------- QA (VLDB Table 6): tau = 0.9 and never rows
# (cut list item 5: the tau = 0.7 / 0.5 rows are shown in Fig. 4a; full table in the technical report)
t = (SRC / "qa.tex").read_text()
t = replace_all(t, [("\\begin{tabular}{l c c c c r r}", "\\begin{tabular}{@{}l c c c c r r@{}}")])
keep, cur = [], None
for line in t.splitlines():
    cells = [c.strip() for c in line.split("&")]
    if len(cells) == 7 and cells[1] in ("0.7", "0.5"):
        continue
    keep.append(line)
(OUT / "qa.tex").write_text("\n".join(keep) + "\n")

# ---------------------------------------------------------------- more graphs (VLDB Table 8): all values
t = (SRC / "extra.tex").read_text()
t = replace_all(t, [(a, b) for a, b in NAMES_T if a in t] +
                [("Lazy attach (Zep)", "Lazy attach"), ("Local repair (= Hybrid)", "Local repair"),
                 ("\\begin{tabular}{l c c c c c c}", "\\begin{tabular}{@{}l c c c c c c@{}}"),
                 ("entity gr.\\ (5)", "entity (5)")])
(OUT / "extra.tex").write_text(t)

# ---------------------------------------------------------------- report reuse (VLDB Table 9)
t = (SRC / "reuse.tex").read_text()
t = replace_all(t, [("\\begin{tabular}{l l l r r r c c}", "\\begin{tabular}{@{}l l l r r r c c@{}}"),
                    ("Fresh reference & all & full & 55 & 164k$^{*}$ & -- &", "Fresh reference & all & full & 55 & 164k$^{*}$ & (ref.) &"),
                    ("Frontier-restr.", "Frontier"), ("update tokens", "tokens")])
(OUT / "reuse.tex").write_text(t)
print("wrote", sorted(p.name for p in OUT.glob("*.tex")))

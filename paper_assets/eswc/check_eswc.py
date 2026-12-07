"""Check the ESWC paper's tables: derived from the regenerated tables (paper_assets/tables, `make all`) by
make_eswc_tables.py, they must equal artifacts/expected_tables_eswc/ byte for byte, and every number in them must
occur in the generated source table (the ESWC layout leaves rows/columns out, never changes a value).
Run after `make all` (or use `make eswc_check`, which runs `make check` first)."""
import re, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent
A = H.parent
EXP = A.parent / "artifacts" / "expected_tables_eswc"
NUM = re.compile(r"-?\d[\d{},]*\.?\d*")
def numbers(t):
    t = re.sub(r"\\(begin|end)\{[^}]*\}(\{[^}]*\})?", " ", t)
    t = re.sub(r"\\(cmidrule|multicolumn|setlength)[^\\\n]*", lambda m: re.sub(r"\{\d+\}|\(lr\)\{[\d-]+\}", " ", m.group(0)), t)
    return [x.replace("{,}", ",") for x in NUM.findall(t)]
out = Path(tempfile.mkdtemp())
subprocess.run([sys.executable, str(H / "make_eswc_tables.py"), str(A / "tables"), str(out)], check=True, capture_output=True)
bad, n = [], 0
for f in sorted(EXP.glob("*.tex")):
    if (out / f.name).read_text() != f.read_text():
        bad.append((f.name, "differs from expected"))
    extra = Counter(numbers((out / f.name).read_text())) - Counter(numbers((A / "tables" / f.name).read_text()))
    n += len(numbers(f.read_text()))
    if extra:
        bad.append((f.name, "numbers not in source table", dict(extra)))
print(f"ESWC tables: {n} numbers in {len(list(EXP.glob('*.tex')))} tables checked")
# ESWC-2: the extra macros of the ESWC text (same-stream DF Leiden values, break-even inputs, second-judge test)
en = out / "eswc_numbers.tex"
subprocess.run([sys.executable, str(H / "make_eswc_numbers.py"), str(en)], check=True, capture_output=True)
if en.read_text() != (A.parent / "artifacts" / "expected_eswc_numbers.tex").read_text():
    bad.append(("eswc_numbers.tex", "differs from artifacts/expected_eswc_numbers.tex"))
else:
    print(f"ESWC extra macros: {en.read_text().count(chr(92) + 'newcommand')} match")
if bad:
    print("MISMATCHES:", *bad, sep="\n  ")
    sys.exit(1)
print("OK: every ESWC table is derived from the regenerated tables without changing a value")

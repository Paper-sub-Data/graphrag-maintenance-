"""ESWC-2: the few extra macros the ESWC text needs, computed from the SAME artifact files and with the same code as
make_assets.py (same-stream modularity and cost of Sahu's DF Leiden vs our frontier-restricted Leiden; the global
break-even inputs). Writes eswc_numbers.tex (default: next to this script); checked by check_eswc.py.
usage: python make_eswc_numbers.py [out.tex]   (results tree: PAPER_RESULTS or make_assets' default)"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import make_assets as MA      # noqa: E402  (only for the results path A)

A = MA.A
V = A / "v2"
S = json.loads((V / "kgv2_heldout_df_leiden_sahu.json").read_text())
F = json.loads((A / "kgv2_heldout_frontier_leiden.json").read_text())
gm = lambda D, m, g, x: float(np.mean([D[k][m][x] for k in S if k.startswith(g + "|")]))  # noqa: E731  (as make_assets)
M = {}
for g, t in (("arxiv|2015", "Arx"), ("collab|2012", "Col")):
    M[f"EsSahuQ{t}"] = f"{gm(S, 'df_leiden_sahu', g, 'Q'):.3f}"
    M[f"EsOursQ{t}"] = f"{gm(F, 'frontier_leiden', g, 'Q'):.3f}"
    M[f"EsSahuC{t}"] = f"{gm(S, 'df_leiden_sahu', g, 'C'):.2f}"
    M[f"EsOursC{t}"] = f"{gm(F, 'frontier_leiden', g, 'C'):.2f}"
# break-even inputs (analysis/v16/w3_summary.py: N* = (R_B - R_GU) / (q_GU - q_B), tau = 0.9)
W3 = json.loads((A / "v16" / "w3_summary.json").read_text())
tco = json.loads((A / "v12" / "b4_tco.json").read_text())["maintainers"]
M["EsBeRMatch"] = f"{W3['exact_abs']['reindex+match']['0.9'] / 1e6:.2f}M"
M["EsBeRZep"] = f"{W3['exact_abs']['zep_attach']['0.9'] / 1e6:.2f}M"
M["EsBeQMatch"] = f"{tco['reindex+match']['query_tokens_measured'] / 1e3:.0f}k"
M["EsBeQZep"] = f"{tco['zep_attach']['query_tokens_measured'] / 1e3:.0f}k"
# second judge (Qwen3-14B) on the 120 local questions: stores significantly WORSE than fresh (paired Wilcoxon on
# recall, as for the main judge; Holm over the stores) -- derived from the cached judgements, no new LLM call
import pandas as pd
from scipy import stats
w = pd.DataFrame(json.loads((A / "qa" / "results_qwen.json").read_text())["per_question"])
piv = w.pivot_table(index="q", columns="store", values="recall")
ref = piv["FRESH|recompute all"]
st = [c for c in piv.columns if c != "FRESH|recompute all"]
ps = []
for c in st:
    d = (piv[c] - ref).dropna()
    p_ = stats.wilcoxon(d, zero_method="zsplit").pvalue if (d != 0).any() else 1.0
    ps.append((p_, d.mean()))
order = sorted(range(len(ps)), key=lambda i: ps[i][0])
holm, run = [0.0] * len(ps), 0.0
for r, i in enumerate(order):
    run = max(run, min(1.0, ps[i][0] * (len(ps) - r)))
    holm[i] = run
M["EsQwNWorse"] = str(sum(1 for i in range(len(ps)) if holm[i] < 0.05 and ps[i][1] < 0))
M["EsQwNStores"] = str(len(st))
M["EsQwNWorseRaw"] = str(sum(1 for p_, dm in ps if p_ < 0.05 and dm < 0))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "eswc_numbers.tex"
out.write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
print(out.read_text())

"""ESWC-1: re-render the two figures that exceed the LNCS text width (12.2 cm = 345.8 pt) from the SAME data and
plotting code as make_assets.py (functions qa_assets, fig_pareto_heldout); only layout parameters change
(figure size, legend columns, shared x label, tick density, line breaks in long labels). Data and marks are
unchanged. Output: eswc/figures/{pareto_heldout,qa}.pdf. Other figures used (overview, noise) are < 12.2 cm."""
import inspect, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))   # paper_assets/
import make_assets as MA                       # noqa: E402  (module import only; nothing runs at import time)

import matplotlib.figure as _mf
_save = _mf.Figure.savefig
CLIP = []
def _checked_save(self, fname, *a, **k):
    """ESWC-2: every data marker (scatter points, line vertices in data coordinates) must lie inside its axes;
    records the closest margin per panel and every point outside (expected only for the documented off-scale
    GraphRAG delta values of the Pareto figure)."""
    import numpy as _np
    from matplotlib.collections import PathCollection
    for ax in self.axes:
        (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
        pts = [c.get_offsets() for c in ax.collections if isinstance(c, PathCollection)]
        pts += [_np.column_stack(l.get_data()) for l in ax.lines if l.get_transform() == ax.transData]
        tx = ax.get_xscale() == "log"
        for P in pts:
            P = _np.asarray(P, float)
            if P.ndim != 2 or not len(P):
                continue
            fx = (_np.log(P[:, 0]) - _np.log(x0)) / (_np.log(x1) - _np.log(x0)) if tx else (P[:, 0] - x0) / (x1 - x0)
            fy = (P[:, 1] - y0) / (y1 - y0)
            name = (Path(str(fname)).name, ax.get_title(loc="left") or ax.get_ylabel() or f"panel{self.axes.index(ax)}")
            inside = (fx >= 0) & (fx <= 1) & (fy >= 0) & (fy <= 1)
            for q in P[~inside]:
                OUT.append((name, tuple(round(float(v), 3) for v in q)))
            if inside.any():
                m = float(_np.min(_np.minimum.reduce([fx[inside], 1 - fx[inside], fy[inside], 1 - fy[inside]])))
                CLIP.append((*name, round(m, 3)))
    return _save(self, fname, *a, **k)
OUT = []
_mf.Figure.savefig = _checked_save
MA.FIG = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "figures"
MA.FIG.mkdir(exist_ok=True)
MA.TAB = Path(tempfile.mkdtemp())                # tables written as a side effect are discarded


def patched(fn, subs):
    src = inspect.getsource(fn)
    for a, b in subs:
        assert a in src, (fn.__name__, a)
        src = src.replace(a, b)
    exec(compile(src, fn.__name__ + "_eswc", "exec"), MA.__dict__)
    return MA.__dict__[fn.__name__]


qa = patched(MA.qa_assets, [
    ('figsize=(4.75, 2.25), gridspec_kw=dict(width_ratios=[1.0, 1.15])',
     'figsize=(4.55, 2.55), gridspec_kw=dict(width_ratios=[1.0, 1.0])'),
    ("papers (char.-matched)\"", "papers\\n(char.-matched)\""),
    # ESWC-2: x ticks cover the data range 22k-744k (axis 18k-1.1M); fonts >= 7 pt at print size
    ('ax.xaxis.set_major_locator(FixedLocator([20, 100, 500]))',
     'ax.xaxis.set_major_locator(FixedLocator([20, 100, 1000])); ax.set_xlim(18, 1100)'),
    ('ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}k"))',
     'ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "1M" if v >= 1000 else f"{v:.0f}k"))'),
    ("fontsize=6.0", "fontsize=7.0"), ("fontsize=6.4", "fontsize=7.0"),
    ("ncol=3,\n              handletextpad=0.3, columnspacing=0.7, handlelength=1.6)",
     "ncol=2,\n              handletextpad=0.3, columnspacing=0.6, handlelength=1.3)"),
    ("bbox_to_anchor=(right0, top0), ncol=2,", "bbox_to_anchor=(right0, top0), ncol=1,"),
])
M = {}
qa(M)

par = patched(MA.fig_pareto_heldout, [
    ("figsize=(7.0, 2.73)", "figsize=(4.7, 3.95)"),
    ('                ax.set_xlabel("report-token cost $\\\\bar C$")',
     '                ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(2))'),
    ("ncol=5", "ncol=2"), ("fontsize=6.3", "fontsize=7.0"), ('(f"coverage {o[\'cov\']}"', '(f"cov. {o[\'cov\']}"'),
    ("            ax.grid(color=\"#e8e7e3\", lw=0.5)", "            ax.margins(x=0.08)\n            ax.grid(color=\"#e8e7e3\", lw=0.5)"),
    ("bbox_to_anchor=(0.5, -0.06)", "bbox_to_anchor=(0.5, 0.115)"),
    ("        half = (len(parts) + 1) // 2\n        note = \"GraphRAG update (delta), off scale:  \" + \";  \".join(parts[:half]) + \"\\n\" + \";  \".join(parts[half:])",
     "        note = \"GraphRAG update (delta), off scale:\\n\" + \";  \".join(parts[:2]) + \"\\n\" + \";  \".join(parts[2:])"),
    ("fig.text(0.5, -0.095,", "fig.text(0.5, 0.105,"),
    ("rect=(0, 0.08, 1, 1)", "rect=(0, 0.35, 1, 1)"),
    ('    fig.savefig(FIG / "pareto_heldout.pdf"',
     '    fig.text(0.53, 0.335, "report-token cost $\\\\bar C$", ha="center", va="center", fontsize=7.5)\n'
     '    fig.savefig(FIG / "pareto_heldout.pdf"'),
])
par(M)
# ESWC-2: Fig. 1 with an en dash in "levels 0–2" (make_overview.py, text change only)
ov = (HERE.parent / "make_overview.py").read_text()
assert '("of levels 0-2", GREY, 0)' in ov and 'HERE / "figures" / "overview.pdf"' in ov
ov = ov.replace('("of levels 0-2", GREY, 0)', '("of levels 0\u20132", GREY, 0)').replace(
    'HERE / "figures" / "overview.pdf"', 'OUT_DIR / "overview.pdf"')
exec(compile(ov, "make_overview_eswc", "exec"), {"__name__": "make_overview_eswc", "__file__": str(HERE.parent / "make_overview.py"),
                                                  "OUT_DIR": MA.FIG})
worst = {}
for f, a, m in CLIP:
    worst[(f, a)] = min(m, worst.get((f, a), 1))
print("closest data point to an axis edge (fraction of the axis; < 0 = clipped):",
      {f"{f}:{a}": m for (f, a), m in worst.items()})
print("points outside the axes:", OUT)
for f in ("qa.pdf", "pareto_heldout.pdf", "overview.pdf"):
    print(f, (MA.FIG / f).stat().st_size)

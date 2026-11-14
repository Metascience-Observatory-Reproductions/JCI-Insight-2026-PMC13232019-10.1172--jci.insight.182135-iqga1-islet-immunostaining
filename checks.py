"""Consistency checks that need no random-number generator (scipy, numpy).

1. Column means and sums of the 'figure 4' sheet, and of the 'figure 3' sheet.
2. The Graph_I_IGT block before the six cells were lowered: mean and SD of the 14 generated values; the six lowered cells.
3. SD ratios between columns.
4. The sheet's own mean, SD and p-value rows (typed values, not formulas) vs the columns above them.
5. What the p-value row is: a paired t test over the first 12 rows, not Student's independent test.
6. SEM per column (the figure legend says 'mean +/- SEM').
7. The 'figure 3' (SELL1) sheet: same pattern, no generator found.

Run:  python checks.py
"""

import csv
import re
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent


def load(fn):
    rows = list(csv.DictReader(open(HERE / fn, encoding="utf-8")))
    cols = list(rows[0])[1:]
    data = {c: {int(r["sheet_row"]): float(r[c]) for r in rows if r[c] != ""} for c in cols}
    return cols, data


cols4, f4 = load("JCI-Insight-2026-PMC13232019-10.1172--jci.insight.182135-iqga1-islet-immunostaining.csv")
cols3, f3 = load("figure_3_sheet.csv")
vals4 = {c: np.array([v for k, v in f4[c].items() if k <= 15]) for c in cols4}
vals3 = {c: np.array([v for k, v in f3[c].items() if k <= 14]) for c in cols3}

print("1. Column means and sums, sheet 'figure 4' (data rows 2-15)")
for c in cols4:
    v = vals4[c]
    print(f"  {c:<12} n={len(v):>2}  mean={float(v.mean())!r:<22} sum={float(v.sum())!r:<22} sheet mean row: {f4[c][17]!r}")
print("  -> the three columns that reproduce in every cell have mean 3.8, 0.09, 0.02 to ~1e-16;")
print("     Graph_I_IGT has mean 27.8/14 = 1.9857142857...")

z = np.random.default_rng(42).standard_normal(52)
w = z[12:26]
sd_unedited = 0.38829013735766205
gen = 2.1 + sd_unedited * (w - w.mean()) / w.std(ddof=1)
pub = vals4["Graph_I_IGT"]
off = gen - pub
edited = [(i + 2, round(float(o), 12)) for i, o in enumerate(off) if abs(o) > 1e-9]
print("\n2. Graph_I_IGT: generated block (seed 42, draws 12-25) vs published")
print(f"  generated block: mean={float(gen.mean())!r}  SD={float(gen.std(ddof=1))!r}")
print(f"  cells equal to the generated value: {int((abs(off) <= 1e-9).sum())} of {len(off)}")
print(f"  cells below the generated value (sheet row, amount): {edited}")
print(f"  total lowered: {sum(o for _, o in edited):.6f};  generated mean 2.1 - total/14 = {2.1 - sum(o for _, o in edited) / 14:.12f}"
      f"  vs published mean {pub.mean():.12f}")
print(f"  published minus generated, in units of the generated SD: "
      f"{', '.join(f'{-o / sd_unedited:.3f}' for _, o in edited)}")

print("\n3. SD ratios between columns (published SD row, Graph_I_IGT = generated SD before lowering)")
sdI_NGT, sdJ_NGT, sdJ_IGT = f4["Graph_I_NGT"][18], f4["Graph_J_NGT"][18], f4["Graph_J_IGT"][18]
print(f"  SD Graph_J_NGT / SD Graph_I_NGT            = {sdJ_NGT / sdI_NGT:.12f}")
print(f"  SD Graph_J_IGT / SD Graph_I_IGT (before lowering) = {sdJ_IGT / sd_unedited:.12f}")
print(f"  mean Graph_I_NGT / mean Graph_J_NGT = {3.8 / 0.09:.4f};  mean Graph_I_IGT(2.1) / mean Graph_J_IGT = {2.1 / 0.02:.1f}")

print("\n4. The sheet's mean (row 17) and SD (row 18) rows vs the columns")
for c in cols4:
    v = vals4[c]
    print(f"  {c:<12} mean row - column mean = {f4[c][17] - v.mean():.2e}   SD row - column SD (ddof=1) = {f4[c][18] - v.std(ddof=1):.2e}")

print("\n5. p-value row (row 19) vs t tests of the NGT column against the IGT column")
for lab, a, b in [("I", "Graph_I_NGT", "Graph_I_IGT"), ("J", "Graph_J_NGT", "Graph_J_IGT")]:
    x, y = vals4[a], vals4[b]
    p_sheet = f4[a][19]
    print(f"  Graph_{lab}: sheet p = {p_sheet:.6e}")
    print(f"     Student, independent, n={len(x)} vs {len(y)}: {stats.ttest_ind(x, y).pvalue:.3e}")
    print(f"     Welch:                                    {stats.ttest_ind(x, y, equal_var=False).pvalue:.3e}")
    p_rel = stats.ttest_rel(x, y[:len(x)]).pvalue
    print(f"     paired, first {len(x)} rows of each column:   {p_rel:.6e}  (sheet - paired = {p_sheet - p_rel:.2e})")

print("\n6. SEM per column ('Data are expressed as mean +/- SEM' in the legend)")
for c in cols4:
    v = vals4[c]
    print(f"  {c:<12} mean {v.mean():.5g} +/- SEM {v.std(ddof=1) / np.sqrt(len(v)):.5g}")

print("\n7. Sheet 'figure 3' (SELL1): the same layout, no generator found (screen/figure3_sheet_screen.json: hits = [])")
for c in cols3:
    v = vals3[c]
    print(f"  {c:<22} n={len(v):>2}  mean={float(v.mean())!r:<22} sheet mean row: {f3[c][16]!r}")
for lab, a, b in [("area", "SELL1_area_NGT", "SELL1_area_IGT"), ("endocrine", "SELL1_endocrine_NGT", "SELL1_endocrine_IGT")]:
    x, y = vals3[a], vals3[b]
    p_rel = stats.ttest_rel(x, y[:len(x)]).pvalue
    print(f"  {lab}: sheet p = {f3[a][18]:.6e}; paired t test on the first {len(x)} rows = {p_rel:.6e}; "
          f"Student independent = {stats.ttest_ind(x, y).pvalue:.3e}")

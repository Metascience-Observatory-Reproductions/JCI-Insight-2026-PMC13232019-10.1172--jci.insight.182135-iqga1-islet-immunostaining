"""Regenerate the 'figure 4' columns of the JCI Insight supplementary spreadsheet with NumPy only.

One program, one seed, four consecutive blocks of standard normal draws (NumPy PCG64, seed 42):

    rng = np.random.default_rng(42);  z = rng.standard_normal(52)
    Graph_I_NGT  <- z[ 0:12]   mean 3.8   SD 0.5427204202399681
    Graph_I_IGT  <- z[12:26]   mean 2.1   SD 0.38829013735766205   (six cells then lowered, see EDITED)
    Graph_J_NGT  <- z[26:38]   mean 0.09  SD 0.02170881680959891
    Graph_J_IGT  <- z[38:52]   mean 0.02  SD 0.007765802747153199
    value = mean + SD * (z - mean(z)) / std(z, ddof=1)       (each block has exactly this mean and SD)

Every published cell is compared with the generated one. 'Reproduced' means equal to 1e-10 (the
values are printed with ~16 digits). Six Graph_I_IGT cells are not equal to the generated value; they
are exactly 0.6, 0.3, 0.1, 0.1, 0.2 and 0.3 lower. They are checked against those offsets, reported
separately and not counted as reproduced. Writes compare.csv. Exits non-zero on any mismatch.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PUBLISHED = HERE / "JCI-Insight-2026-PMC13232019-10.1172--jci.insight.182135-iqga1-islet-immunostaining.csv"
TOL = 1e-10

# column: (first draw, last draw + 1, mean, SD)
BLOCKS = {
    "Graph_I_NGT": (0, 12, 3.8, 0.5427204202399681),
    "Graph_I_IGT": (12, 26, 2.1, 0.38829013735766205),
    "Graph_J_NGT": (26, 38, 0.09, 0.02170881680959891),
    "Graph_J_IGT": (38, 52, 0.02, 0.007765802747153199),
}
# sheet row -> amount by which the published Graph_I_IGT cell is below the generated one
EDITED = {3: 0.6, 4: 0.3, 5: 0.1, 6: 0.1, 8: 0.2, 13: 0.3}

rng = np.random.default_rng(42)
z = rng.standard_normal(52)
GEN = {}
for col, (a, b, mean, sd) in BLOCKS.items():
    w = z[a:b]
    GEN[col] = mean + sd * (w - w.mean()) / w.std(ddof=1)

rows = list(csv.DictReader(open(PUBLISHED, encoding="utf-8")))
data_rows = [r for r in rows if 2 <= int(r["sheet_row"]) <= 15]
out = []
ok = {c: 0 for c in BLOCKS}
n = {c: 0 for c in BLOCKS}
offset_ok = offset_n = 0
for r in data_rows:
    sheet_row = int(r["sheet_row"])
    rec = {"sheet_row": sheet_row}
    for col, (a, b, mean, sd) in BLOCKS.items():
        i = sheet_row - 2
        if r[col] == "" or i >= b - a:
            for k in ("published", "generated", "diff"):
                rec[f"{col}_{k}"] = ""
            continue
        pub, gen = float(r[col]), float(GEN[col][i])
        d = pub - gen
        rec[f"{col}_published"] = repr(pub)
        rec[f"{col}_generated"] = repr(gen)
        rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
        if col == "Graph_I_IGT" and sheet_row in EDITED:
            offset_n += 1
            offset_ok += abs(d + EDITED[sheet_row]) <= TOL
        else:
            n[col] += 1
            ok[col] += abs(d) <= TOL
    out.append(rec)
# a published value beyond the generated length would be a mismatch
extra = sum(1 for r in data_rows for col, (a, b, _, _) in BLOCKS.items() if r[col] != "" and int(r["sheet_row"]) - 2 >= b - a)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for col in BLOCKS:
    print(f"{col}: {ok[col]} of {n[col]} cells reproduced")
print(f"Graph_I_IGT, six further cells: {offset_ok} of {offset_n} equal the generated value minus a round offset "
      f"({', '.join(str(v) for v in EDITED.values())}); not counted as reproduced")
tot_ok, tot_n = sum(ok.values()), sum(n.values())
print(f"\n{tot_ok} of {tot_n} cells reproduced (seed 42, NumPy PCG64 standard normals 0-51, four columns); "
      f"{offset_ok} of {offset_n} lowered cells match the offset check.")
sys.exit(0 if tot_ok == tot_n and offset_ok == offset_n and not extra else 1)

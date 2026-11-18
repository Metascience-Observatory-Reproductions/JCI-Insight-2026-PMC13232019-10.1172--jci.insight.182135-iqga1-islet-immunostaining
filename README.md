# Reproducing data in "Proteomic analyses of human islets reveal potential markers of β cell dysfunction during prediabetes" with a random number generator

**Summary**

- Sheet `figure 4` of the paper's supporting-data file (`jciinsight-11-182135-s124.xlsx`) holds four columns that the paper presents as the source data of the Figure 4I/J immunostaining quantification of IQGA1+ cells. 46 of their 52 cells are equal to the output of one NumPy program.
- Recipe: `np.random.default_rng(42).standard_normal(52)`, split into four consecutive blocks (draws 0–11, 12–25, 26–37, 38–51) for `Graph_I_NGT`, `Graph_I_IGT`, `Graph_J_NGT` and `Graph_J_IGT`. Each block is set to a round mean (3.8, 2.1, 0.09, 0.02).
- The other 6 cells, all in `Graph_I_IGT`, are lower than the generated value by 0.6, 0.3, 0.1, 0.1, 0.2 and 0.3. With those offsets they match to 1e-10; they are not counted as reproduced.
- The paper does not say these values were generated. It presents them as quantified immunostaining ("These findings independently validate our proteomic data").
- The p-values typed under the columns equal a paired t test on the first 12 rows of each column pair, while the Methods name "Student’s 2-tailed t test".

## Paper

Cefalo CMA, Mezza T, Quero G, Alfieri S, Lucchetti D, Colella F, Sgambato A, Qian W-J, Mari A, Pontecorvi A, Giaccari A, Kulkarni RN. "Proteomic analyses of human islets reveal potential markers of β cell dysfunction during prediabetes". *JCI Insight* 2026;11(9):e182135.
DOI: [10.1172/jci.insight.182135](https://doi.org/10.1172/jci.insight.182135) · Europe PMC: [PMC13232019](https://europepmc.org/article/PMC/PMC13232019)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table or Dataset

The file is the paper's "Supporting data values" (`jciinsight-11-182135-s124.xlsx`), sheet `figure 4`: columns `Graph_I_NGT`, `Graph_I_IGT`, `Graph_J_NGT`, `Graph_J_IGT`, 12–14 values each (sheet rows 2–15), then three unlabelled rows: a mean (row 17), an SD (row 18) and p-values (row 19). They are typed numbers, not formulas. The transcription is `JCI-Insight-2026-PMC13232019-10.1172--jci.insight.182135-iqga1-islet-immunostaining.csv`.

What the paper says about them:

- Data availability: "Supporting data values for all figures and supplemental figures are provided in the Supporting Data Values file."
- Results: "A lower percentage of IQGA1 + cells within islets was observed in the IGT individual (Figure 4I), and a similar trend was noted in the exocrine tissue, with fewer IQGA1 + cells in the IGT versus the NGT individuals (Figure 4J)."
- Figure 4 legend: "quantification of total IQGA1 + cells within islets, assessed across entire pancreatic sections (at least 10 islets per section) in individuals with NGT (green box) compared with those with IGT (red box)" (panel I; panel J is the same for exocrine cells). It ends: "Data are expressed as mean ± SEM."
- Methods, Statistics: "All data are expressed as mean ± SEM, except where otherwise indicated. Differences between means were tested using Student’s 2-tailed t test."
- Methods, Multiplex spatial imaging: sections were imaged on a PhenoImager HT 2.0 and processed "with HALO software (Indica Labs LLC)". The Methods and the legends do not mention simulation, random numbers or generated values.

I read column I as Figure 4I and column J as Figure 4J from the sheet's names and the legend; I have not compared the plotted points with the sheet (see Open checks).

## Finding

```python
import numpy as np
z = np.random.default_rng(42).standard_normal(52)
blocks = {"Graph_I_NGT": (0, 12, 3.8, 0.5427204202399681),
          "Graph_I_IGT": (12, 26, 2.1, 0.38829013735766205),
          "Graph_J_NGT": (26, 38, 0.09, 0.02170881680959891),
          "Graph_J_IGT": (38, 52, 0.02, 0.007765802747153199)}
for col, (a, b, mean, sd) in blocks.items():
    w = z[a:b]
    value = mean + sd * (w - w.mean()) / w.std(ddof=1)     # one value per row of the column
```

- Stream positions are consecutive (0–11, 12–25, 26–37, 38–51): one program drew the four columns in order, with no gap.
- Each block has exactly the round mean named above. The SDs are not round; for three columns they are the sheet's own SD row, and for `Graph_I_IGT` the SD is fitted to the 8 unlowered cells. That block's mean then comes out as 2.1 over all 14 draws, although only 8 cells were used to fit it.
- `Graph_I_NGT`, `Graph_J_NGT` and `Graph_J_IGT` match in every cell (12, 12 and 14 cells). `Graph_I_IGT` matches in 8 of 14 cells.
- The other six `Graph_I_IGT` cells (sheet rows 3, 4, 5, 6, 8, 13) are 0.6, 0.3, 0.1, 0.1, 0.2 and 0.3 below the generated value, i.e. 0.26 to 1.5 generated SDs. Their offsets sum to 1.6; the generated mean 2.1 minus 1.6/14 is the published mean 1.985714… (27.8/14).
- The paper does not say that any of these values were generated.
- The values are in the sheet to 15–16 digits, so "published" and "generated" differ only by rounding of doubles (up to about 1e-14).

Run `python replay.py`. It prints, last line:

```
46 of 46 cells reproduced (seed 42, NumPy PCG64 standard normals 0-51, four columns); 6 of 6 lowered cells match the offset check.
```

## Published vs generated values

Five significant digits; the full values are in `compare.csv` (`published`, `generated`, `diff` per column). **Bold** cells are the six lowered cells, where published differs from generated.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Graph_I_NGT</th><th colspan="2">Graph_I_IGT</th><th colspan="2">Graph_J_NGT</th><th colspan="2">Graph_J_IGT</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>4.0527</td><td>4.0527</td><td>2.1183</td><td>2.1183</td><td>0.097265</td><td>0.097265</td><td>0.0029971</td><td>0.0029971</td></tr>
<tr><td>3</td><td>3.2913</td><td>3.2913</td><td><b>2.107</b></td><td><b>2.707</b></td><td>0.093044</td><td>0.093044</td><td>0.025918</td><td>0.025918</td></tr>
<tr><td>4</td><td>4.305</td><td>4.305</td><td><b>2.041</b></td><td><b>2.341</b></td><td>0.09424</td><td>0.09424</td><td>0.027358</td><td>0.027358</td></tr>
<tr><td>5</td><td>4.4127</td><td>4.4127</td><td><b>1.5051</b></td><td><b>1.6051</b></td><td>0.094698</td><td>0.094698</td><td>0.024248</td><td>0.024248</td></tr>
<tr><td>6</td><td>2.7755</td><td>2.7755</td><td><b>2.1863</b></td><td><b>2.2863</b></td><td>0.13798</td><td>0.13798</td><td>0.0054673</td><td>0.0054673</td></tr>
<tr><td>7</td><td>3.1429</td><td>3.1429</td><td>1.5498</td><td>1.5498</td><td>0.073519</td><td>0.073519</td><td>0.019416</td><td>0.019416</td></tr>
<tr><td>8</td><td>3.9525</td><td>3.9525</td><td><b>2.369</b></td><td><b>2.569</b></td><td>0.070842</td><td>0.070842</td><td>0.017622</td><td>0.017622</td></tr>
<tr><td>9</td><td>3.7011</td><td>3.7011</td><td>2.054</td><td>2.054</td><td>0.063214</td><td>0.063214</td><td>0.019207</td><td>0.019207</td></tr>
<tr><td>10</td><td>3.8706</td><td>3.8706</td><td>1.9792</td><td>1.9792</td><td>0.099382</td><td>0.099382</td><td>0.029349</td><td>0.029349</td></tr>
<tr><td>11</td><td>3.3971</td><td>3.3971</td><td>1.704</td><td>1.704</td><td>0.11236</td><td>0.11236</td><td>0.019283</td><td>0.019283</td></tr>
<tr><td>12</td><td>4.3781</td><td>4.3781</td><td>2.7598</td><td>2.7598</td><td>0.080917</td><td>0.080917</td><td>0.026358</td><td>0.026358</td></tr>
<tr><td>13</td><td>4.3205</td><td>4.3205</td><td><b>1.696</b></td><td><b>1.996</b></td><td>0.062547</td><td>0.062547</td><td>0.016859</td><td>0.016859</td></tr>
<tr><td>14</td><td></td><td></td><td>1.8441</td><td>1.8441</td><td></td><td></td><td>0.020301</td><td>0.020301</td></tr>
<tr><td>15</td><td></td><td></td><td>1.8864</td><td>1.8864</td><td></td><td></td><td>0.025618</td><td>0.025618</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Round means.** The published column means are 3.8, 0.09 and 0.02 (to about 1e-16) for `Graph_I_NGT`, `Graph_J_NGT` and `Graph_J_IGT`; column sums are 45.6, 1.08 and 0.28. `Graph_I_IGT` has sum 27.8 and mean 1.985714….
2. **The lowered cells.** Six `Graph_I_IGT` cells are 0.6, 0.3, 0.1, 0.1, 0.2 and 0.3 below the generated value (sum 1.6); the other eight are equal to it.
3. **SD ratios.** The SD of `Graph_J_NGT` is 0.04000000000 times that of `Graph_I_NGT`, and the SD of `Graph_J_IGT` is 0.02000000000 times the generated (before the six cells were lowered) SD of `Graph_I_IGT`.
4. **Summary rows.** The sheet's mean and SD rows equal the mean and SD of the column above them, lowered cells included (differences ≤ 6e-15).
5. **p-values.** Row 19 gives 6.572926e-07 (`Graph_I`) and 1.083800e-06 (`Graph_J`). A paired t test on the first 12 rows of each NGT/IGT pair gives the same values (differences about 2e-21). Student's independent t test gives 2.094e-10 and 4.419e-11; Welch's gives 9.545e-09 and 6.786e-08. The Methods name Student's 2-tailed t test; a paired design is not described, and the legend says the groups are "individuals" while the Results say "the IGT individual".
6. **SEM.** The legend says "mean ± SEM"; the columns give 3.8 ± 0.157, 1.986 ± 0.089, 0.09 ± 0.0063 and 0.02 ± 0.0021.
7. **Sheet `figure 3` (SELL1).** It has the same layout. Both NGT columns have round means (0.12 and 0.025) and the p-values (9.33e-07, 6.15e-07) equal paired t tests on the first 12 rows; the IGT columns (13 values) have non-round means. No generator in the index matched (`screen/figure3_sheet_screen.json`), so I list it below, not as a finding.

## Not explained

- **Why six `Graph_I_IGT` cells are lower.** The offsets are round and the published mean and SD rows include them. How the cells came to differ from the generated values is not shown by the file.
- **The SDs.** They are not round, and the 0.04 and 0.02 ratios between columns are unexplained.
- **Sheet `figure 3`.** Round NGT means and paired-test p-values suggest a similar construction; I found no generator and seed that reproduce it.
- **Other sheets** (`figure 1`, `Figure 2`, `figure 5`, `figure 6`, `supplementary figures`). The original screen tested 870 sequences in this file and reported hits only in `figure 4` (`screen/original_run_meta.json`, `screen/original_findings.v2.json`); I did not look for derived relationships on them.
- **Direction.** The legend says "IQGA1 immunoreactivity appears higher in IGT islets compared with NGT islets", whereas the Results say "IQGA1 + was reduced in islets from the individual with IGT". The published columns have `Graph_I_IGT` lower than `Graph_I_NGT`.
- **What the 12 and 14 rows are** (islets, fields, or cells) is not stated beyond "at least 10 islets per section".

## Open checks

- Compare the points plotted in Figure 4I/J of the article PDF with the sheet's values.
- Look for an earlier version (thesis, preprint, conference abstract) of the IQGA1/SEL1L quantification, and for the Supplemental Methods and Table 4.
- Consider whether the sheet is a placeholder or an intermediate table rather than the analysis output.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- NumPy `default_rng(42)` is the PCG64 bit generator; `standard_normal` draws are consecutive, so the four columns use draws 0–11, 12–25, 26–37 and 38–51 of one stream.
- The detector fitted each block as `a + b * z`: `3.8801417144 + 0.5661980879 z`, `0.0837994983 + 0.0252963673 z` and `0.0158084595 + 0.0155387325 z` for the three columns it flagged. These equal the recipe above with the block mean subtracted from the draws, i.e. `a = mean - sd * mean(w)/std(w)` and `b = sd/std(w)`. `Graph_I_IGT` (draws 12–25) was not flagged by the detector: six of its cells are not on the fitted line.
- `replay.py` counts a cell as reproduced if |published − generated| ≤ 1e-10.
- In "Generator details" below, the sentence about the polar method describes NumPy's legacy generator; this paper's stream is the newer PCG64 (`default_rng`), which draws normals one at a time.

## Related reproductions

None: no other flagged paper's author list shares an author with this one.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | jciinsight-11-182135-s124.xlsx [figure 4], column 'Graph_J_IGT' | `rng = np.random.default_rng(42)`, then `rng.normal(0.0158084595, 0.0155387325, 52)` | — | 38–51 | 14 of 14 |
| F1B2 | jciinsight-11-182135-s124.xlsx [figure 4], column 'Graph_I_NGT' | `rng = np.random.default_rng(42)`, then `rng.normal(3.8801417144, 0.5661980879, 12)` | — | 0–11 | 12 of 12 |
| F1B3 | jciinsight-11-182135-s124.xlsx [figure 4], column 'Graph_J_NGT' | `rng = np.random.default_rng(42)`, then `rng.normal(0.0837994983, 0.0252963673, 38)` | — | 26–37 | 12 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `JCI-Insight-2026-PMC13232019-10.1172--jci.insight.182135-iqga1-islet-immunostaining.csv` | sheet `figure 4` of `jciinsight-11-182135-s124.xlsx`, transcribed (rows 2–19) |
| `figure_3_sheet.csv` | sheet `figure 3`, transcribed, used by `checks.py` |
| `replay.py` | regenerates the four columns with NumPy, compares every cell, writes `compare.csv` |
| `compare.csv` | published, generated and diff per cell |
| `checks.py` | the seven supporting observations |
| `screen/` | detector output for sheet `figure 3` and the original screen's run metadata and findings |
| `requirements.txt` | `numpy`, `scipy`, `openpyxl` (openpyxl only if you rebuild the CSVs) |
| `sources/` | the downloaded spreadsheet (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding support). "This work is the result of NIH funding, in whole or in part, and is subject to the NIH Public Access Policy. Through acceptance of this federal funding, the NIH has been given a right to make the work publicly available in PubMed Central. NIH (R01DK67536, R01HD105947, and R01DK132900 to RNK). NIH (P30DK036836 to the Joslin Diabetes Research Center). Università Cattolica del Sacro Cuore (Fondi Ateneo Linea D.3.2 to TM). Ministero dell’Istruzione, dell’Università e della Ricerca (PRIN 2015373Z39_006 to TM). Ministero della Salute (GR-2018-12365577 to TM). Fondazione Diabete Ricerca (FODIRI-MSD 2014/2015 to CMAC). European Association for the Study of Diabetes (Albert Reynolds Travel Fellowship) to CMAC. Diabetes Wellness Research Foundation Chair to RNK."

# Figures

Scripts that redraw Figs. 3 to 5 from the result tables of this repository. Every plotted value is one
row of a table; a script stops when a row is missing, ambiguous, or differs from the value it expects.

| Script | Shows | Tables read |
|---|---|---|
| `fig3.py` | (a) mean loss added by one change to the record at a time; (b) loss added against the size of a gain, pointing or arrival-prior error | `results/A1.csv`, `X04.csv`, `T3.csv`, `T4.csv`, `V42.csv`, `results/earlier/E9.csv` |
| `fig4.py` | (a) mean loss of four selectors on the seven main, four other and all eleven scenes; (b) worth of the record in local full sweeps | `results/A1.csv`, `B1.csv`, `B2.csv` |
| `fig5.py` | (a) mean loss against the number of probes on Testbed 1; (b) six bookkeeping errors on 12 receivers of five public collections | `bench/results/X6.csv`, `results/A1.csv`, `X01.csv`, `G1.csv`, `G1_per_receiver_wide.csv`, `results/earlier/E3.csv` |

Redraw all three from the repository root:

    python3 figures/fig3.py && python3 figures/fig4.py && python3 figures/fig5.py

Each script writes a PDF and a 600 dpi PNG to `figures/out/`. `figstyle.py` holds the shared style and the
table reader. `results/earlier/` holds two aggregate tables of an earlier run under their original names.

The files in `out/` were drawn with Python 3.12.3, matplotlib 3.10.3 and NumPy 2.3.1, with Arial installed.
Without Arial, matplotlib falls back to another sans-serif face and a text-overlap check may stop a run.

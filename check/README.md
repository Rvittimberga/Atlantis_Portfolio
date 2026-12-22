# Atlantis Future Generations Fund – portfolio model check

`Atlantis_AFGF_portfolio_check.ipynb` is an independent recomputation of the Excel portfolio model
`Atlantis_AFGF_portfolio_model.xlsx`. Starting from the raw data stored in the workbook (Bloomberg
extracts, Fama–French factors, Hamilton Lane indices, ETF holdings), it rebuilds every number in
Python and checks it against the value Excel computed. Each check prints the largest gap
`max |Python − Excel|` and stops with an `AssertionError` if the gap is above its tolerance.

No Bloomberg terminal or internet connection is needed: all data are read from the workbook.

## What is checked

| § | Recomputed in Python | Workbook sheets |
|---|---|---|
| 1 | Monthly US$ returns (unhedged foreign holdings converted at month-end FX); quarterly returns, Hamilton Lane funds de-smoothed (Geltner) | Data, FX (Bloomberg), BBG gold → Risk data |
| 2 | Volatility (historical, EWMA, de-smoothing, J.P. Morgan floor); correlation, nearest valid matrix (Higham) and stress | Risk data, Portfolio |
| 3 | Expected returns: Grinold–Kroner / earnings yield, bond yield + hedge carry, CAPM, private-market premia, gold; Reference 70/30 | BBG data, CMA |
| 4 | Views: confidence × α added to the base returns | Portfolio (section C) |
| 5 | Resampled maximum-Sharpe portfolio (1,000 draws, SLSQP) and its results | Portfolio |
| 6 | One-year stories (bad / regular / good) and Monte Carlo expected shortfall (100,000 paths) | Portfolio |
| 7 | The five hedges: S&P 500 and MDY put spreads, copper put spread, JPY / EUR / GBP hedges; cash needed | Derivatives, BBG derivatives |
| 8 | Beta to MSCI ACWI, Fama–French 5 factors + momentum, regional and currency look-through | Factors & FX, FF factors, BBG holdings |
| 9 | Tracking error of the ESG exclusions, carbon intensity (WACI), rebalancing simulation | Implementation & ESG, BBG ESG |
| 10 | Backtest Jan-2012 – Jun-2026 against the Reference 70/30 | Backtest, BBG backtest |
| 11 | Brinson–Fachler attribution linked with Carino factors; ex-ante attribution | Attribution |
| 12 | Part C: VaR and ES, bond sleeve expected loss and CS01, FX counterparty exposure, stress tests | VaR & ES, Credit & counterparty, Stress tests, BBG daily, BBG 2008 |

## Folder layout

The notebook looks for the workbook **one folder above itself** (`../Atlantis_AFGF_portfolio_model.xlsx`):

```
project/
├── Atlantis_AFGF_portfolio_model.xlsx
└── check/
    ├── Atlantis_AFGF_portfolio_check.ipynb
    ├── requirements.txt
    ├── README.md
    └── outputs/            # created when the notebook runs
```

To keep the workbook somewhere else, change `WORKBOOK` in the first code cell.

## Setup

Python 3.12 or later (the notebook was run with Python 3.13).

```bash
cd project/check
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The package versions are pinned to the ones the notebook was run with. Most checks compare to
1e-12, so newer versions of NumPy, pandas or SciPy may move the optimiser or the random draws enough
to trip a check even when the model is correct.

## Running

Interactively:

```bash
jupyter lab Atlantis_AFGF_portfolio_check.ipynb
```

then *Run → Run All Cells*. Or headless, saving the results into the notebook:

```bash
jupyter nbconvert --to notebook --execute --inplace Atlantis_AFGF_portfolio_check.ipynb
```

Run it from the notebook's own folder: both the workbook path and `outputs/` are relative to it.
The slowest cells are the resampling (1,000 optimisations, §5) and the rebalancing simulation
(5,000 paths × 60 months × 3 rules, §9).

The last line should read:

```
All checks passed. Saved: ['correlation_used.csv', 'derivatives.csv', 'factor_exposures.csv', 'one_year_stories.csv', 'portfolio.csv', 'results.csv']
```

## Outputs (`outputs/`)

| File | Content |
|---|---|
| `portfolio.csv` | For each of the 25 holdings: exposure, base expected return, confidence, expected return with views, volatility used |
| `one_year_stories.csv` | Bad / regular / good one-year return of each holding |
| `factor_exposures.csv` | Fama–French + momentum loadings and the ACWI beta of each holding |
| `correlation_used.csv` | 25 × 25 stressed correlation matrix used for the optimisation |
| `derivatives.csv` | The 9 derivative legs: contracts, notional, delta-adjusted exposure, premium / carry (US$) |
| `results.csv` | Portfolio expected return, volatility, Sharpe ratios, net compound return, 95% ES, probability of a loss, and the same for the Reference 70/30 |

## Tolerances

| Check | Tolerance |
|---|---|
| Most numbers | 1e-12 to 1e-9 |
| Portfolio weights | one rounding step (0.01%) |
| Derivative legs, regional and currency tables | US$ 0.001 (on amounts of hundreds of millions of US$) |
| Best compound return inside the mandate | 1e-6 (separate optimisation) |
| Rebalancing simulation | 0.002 (band decisions are thresholds, so 1e-15 differences can flip a few of the 300,000 path-months) |

Random draws use fixed seeds: `SEED` from the Portfolio sheet for the resampling, `SEED + 1` for the
Monte Carlo, and 2026 for the rebalancing simulation, so every run gives the same numbers.

## Troubleshooting

- **`Workbook not found`** – the workbook is not one folder above the notebook, or Jupyter was started
  from another folder. See *Folder layout*.
- **Errors mentioning `NoneType`, or checks failing with `nan`** – the workbook is read with `data_only=True`, i.e. the
  values Excel last saved. A workbook generated or edited by a script must be opened and saved in
  Excel once so that every formula has a stored result.
- **`UserWarning: Unable to read chart …`** from openpyxl – harmless: openpyxl skips two charts it
  cannot parse; the cell values are unaffected.
- **`Pandas4Warning … arguments of sum will be keyword-only`** – harmless with pandas 3.x.
- **`NameError: display`** – the notebook is being run as a plain Python script; run it in Jupyter
  or with `nbconvert` as shown above.

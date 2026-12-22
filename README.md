# Atlantis Future Generations Fund: strategic asset allocation

A full portfolio-construction and risk project for a fictional US$20 billion sovereign wealth fund. It covers capital market assumptions, resampled optimisation, hedging, backtesting, attribution, VaR and expected shortfall, stress tests and ESG limits. The Excel model was rebuilt independently in Python and passes 50 checks.

**[Read the report (PDF, 10 pages)](Atlantis_AFGF_Report.pdf)** · [Slides](Atlantis_AFGF_Slides.pdf) · [Notebook](check/Atlantis_AFGF_portfolio_check.ipynb) · [Model results](Atlantis_AFGF_results.xlsx)

## The problem

The fund makes no withdrawals before 2040 and targets **US CPI + 6% a year**. Its mandate sets volatility at 14–18%, a one-year 95% expected shortfall no worse than −30%, private markets at 20% or less, and any single company at 3% or less. The benchmark for comparison is a 70/30 mix of global equities and bonds.

## Results

| | Proposed portfolio | Reference 70/30 |
|---|---:|---:|
| Expected return, net, at market prices | 7.60% | 6.71% |
| Expected return, net, with views | 8.38% | 6.71% |
| Return target | 8.37% | 8.37% |
| Expected volatility | 15.7% | 12.6% |
| Sharpe ratio, with views | 0.36 | 0.27 |
| One-year 95% expected shortfall | 29.5% | – |
| Loss in a 2007–09 replay, after hedges | 43.9% | 36.6% |
| Backtest return, 2012–2026 | 11.3% | 9.0% |

![Proposed allocation against policy ranges](images/allocation.png)

![Efficient frontier](images/frontier.png)

![Backtest and drawdown](images/backtest.png)

## What the numbers do not prove

- **The target depends on views.** Without the views on nine companies, the expected return is 0.8 points short of the target.
- **The backtest is flattered** by hindsight in the stock choice and by smoothed private-market prices. With both removed, the portfolio earns 9.2% a year against 9.0% for the reference, with a lower Sharpe ratio (0.59 against 0.72).
- **A 2008-type crisis would cost more than the 70/30 mix**, even after hedging.

## Method

1. **Data:** 25 holdings and 180 months of US-dollar returns. Private-market indices are de-smoothed (Geltner).
2. **Risk:** the highest of historical, EWMA and long-term-assumption volatility. Correlations are repaired (Higham) and stressed 25% toward 1.
3. **Expected returns:** Grinold–Kroner and earnings yield for equity indices, CAPM for single companies, yield plus hedge carry for bonds.
4. **Optimisation:** Michaud resampling, with 1,000 maximum-Sharpe portfolios solved inside every mandate limit (SLSQP).
5. **Evaluation:** backtest, Brinson–Fachler attribution with Cariño linking, Fama–French five factors plus momentum.
6. **Risk analysis:** VaR and ES, 100,000-path Monte Carlo, historical stress tests, liquidity ladder, counterparty exposure, carbon intensity.

![Listed equities by country](images/map.png)

![Stress tests](images/stress.png)

## Repository

| Path | Content |
|---|---|
| `Atlantis_AFGF_Report.pdf` | The written proposal |
| `Atlantis_AFGF_Slides.pdf` | The slides presented to the Investment Board |
| `Atlantis_AFGF_results.xlsx` | Results of the 15 calculation sheets, values only |
| `check/` | Python notebook that rebuilds the model, with its saved outputs |
| `report_source/` | LaTeX source and the script that draws every figure |

## Running the code

The saved outputs in the notebook show the full run. To execute it again you need the full workbook, `Atlantis_AFGF_portfolio_model.xlsx`, in the root of the repository. **It is not published**, because it contains market data licensed from Bloomberg and other providers.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r check/requirements.txt matplotlib
cd check && jupyter lab Atlantis_AFGF_portfolio_check.ipynb
```

See [`check/README.md`](check/README.md) for what each section verifies.

## Credits

Group project (six students) for the MIM in Strategic Asset Management at ESCP Business School, 2026/27. The report was written on top of the group's model, notebook and slides. Generative AI (Claude, Anthropic) was used to draft the report, draw its figures and re-run the model checks.

Atlantis, the fund and its Board are fictional. This is academic work, not investment advice.

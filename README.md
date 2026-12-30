# Copom surprises and credit in Brazil: rates, new loans and delinquency, households vs firms

**Página do projeto:** https://romulohsp21.github.io/monetary-surprises-credit/

**Question.** When the Copom surprises the market, what happens to the credit
market, and is it different for households (PF) and firms (PJ)? I look at the
interest rates banks charge on new loans, the volume of new loans, and the share of
loans more than 90 days overdue.

**Why it matters.** The credit channel is one of the main ways monetary policy
reaches the economy. For a bank, the speed and size of the pass-through drive pricing,
origination and provisioning. A recent BCB study (March 2026) looked at new loans
only. Delinquency, the credit-risk side, was left open.

**Short answer.** Lending rates respond fast and clearly. New loans respond slowly
(after more than a year), mostly for households. For delinquency the data cannot give
a causal answer: only 16–18 Copom meetings in the usable sample surprised the market.

## Key figure

![Responses to a +25 bp Copom surprise](results/figures/fig2_irf_main.png)

*Responses to a +25 bp surprise, March 2011 to December 2024. Dark band 68%, light
band 90% (Newey–West HAC).*

## Headline results (per +25 bp surprise, 90% CI)

| | after 12 months | after 24 months |
|---|---|---|
| Selic target itself (auxiliary) | +2.25 p.p. [1.40, 3.11] | +2.13 p.p. [0.85, 3.42] |
| Lending rate, total | **+2.33 p.p.** [1.18, 3.48] | **+3.14 p.p.** [1.68, 4.61] |
| Lending rate, households | **+2.75 p.p.** [1.18, 4.32] | **+3.92 p.p.** [2.09, 5.75] |
| Lending rate, firms | **+1.83 p.p.** [1.11, 2.55] | +1.98 p.p. [0.74, 3.23] |
| Real new loans, households | −1.3% [−6.0, 3.4] | **−8.7%** [−14.5, −2.9] |
| Real new loans, firms | −0.5% [−6.0, 5.1] | −6.5% [−15.4, 2.4] |
| Delinquency 90+, households | +0.06 p.p. [−0.05, 0.17] | +0.13 p.p. [0.00, 0.26] |
| Delinquency 90+, firms | +0.05 p.p. [−0.09, 0.18] | +0.28 p.p. [0.05, 0.51] |

Bold means the 90% CI excludes zero **and** the randomisation (permutation)
p-value is at most 0.05.

- **Rates.** Pass-through is fast: +0.6 p.p. after 3 months. It is roughly the size
  of the Selic's own move. A surprise usually marks the start of a policy cycle the
  market had not priced, so a 25 bp surprise is followed by about 2.25 p.p. of
  Selic within a year. Household rates move more than firm rates in p.p.
  In a direct (post hoc) test, the household-minus-firm rate gap widens by 1.0 p.p.
  at 12 months (p = 0.08) and 2.0 p.p. at 24 months (90% CI 1.1–3.0).
- **New loans.** Nothing detectable in the first year. The minimum detectable effect
  is about 8%, so small effects cannot be ruled out. Household new loans fall about
  9% by year two.
- **Delinquency.** Positive point estimates appear only at long horizons. They are
  borderline under HAC inference and not significant under the permutation test, and
  a time-shifted placebo **fails** for delinquency. Copom surprises cluster at
  turning points of the credit cycle. **I do not claim a causal effect on
  delinquency.**
- **Replication of BCB (2026).** The negative effect on household long-term free
  credit is reproduced approximately: −2.35% per 1 p.p. of Selic at 12 months, vs
  −3.7% in the box. The firm long-term result (−6.2% in the box) is **not**
  reproduced under my pre-registered specification (−0.24%). It comes back only in a
  post hoc variant where the instrument is weak.
- **Power.** 127 meetings (Mar/2011–Dec/2026) with 21 non-zero surprises: 11 of
  +0.25, 8 of −0.25, 2 of −0.50. Only 16–18 of them fall in the usable main sample.
  Wide bands are the expected outcome of this design, not a failure of it.

## Data (all public Banco Central do Brasil sources, accessed 2026-12-29)

| Source | What | URL |
|---|---|---|
| SGS API | Selic target (432), IPCA (433), IBC-Br s.a. (24364); lending rates 20714/20715 (PJ)/20716 (PF); new loans 20631/20632 (PJ)/20633 (PF); delinquency 21082/21083 (PJ)/21084 (PF); free-credit sub-series | `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial=..&dataFinal=..` |
| Olinda OData (Focus) | Per-meeting Selic expectations, resource `ExpectativasMercadoSelic` | `https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/` |
| BCB website API | Copom meeting history and decisions | `https://www.bcb.gov.br/api/servico/sitebcb/historicotaxasjuros` |

In SGS, **21083 is firms and 21084 is households**. The codes were checked
against the titles in the BCB open-data catalogue, and a test enforces the
mapping. **No synthetic data are used in any result.** Simulated data appear only
inside `tests/test_lp.py`, to check the estimator.

## Method

- **Surprise** = decided target − median Focus forecast for that meeting, from the
  last survey dated **strictly before the first day** of the meeting. A test injects
  fake forecasts dated on or after each meeting and shows that the surprises do not
  change. Meetings where the decision matched the consensus count as zeros.
- **Local projections** (Jordà, 2005), monthly, h = 0..24:
  `y(t+h) − y(t−1) = a + b·surprise(t) + 3 lags of [Δy, ΔSelic, IPCA, ΔlogIBC-Br] + month dummies`.
  Newey–West standard errors with bandwidth h+1, 68% and 90% bands.
- **Main sample** has outcome data only up to **December 2024**. The 2025 accounting
  rules (CMN Res. 4,966) mechanically raised measured delinquency. The BCB attributes
  about 70% of the H1-2025 rise to them.
- **Pre-registered** design in [`docs/design.md`](docs/design.md), frozen before
  estimation. Post hoc additions are listed in its addendum and labelled in every
  table.
- **Robustness**: excluding 2020–21; extended sample to Nov/2026; full decision and
  Focus-path revisions as alternative regressors; time-shifted and permutation
  placebos; sign split; lag-augmented HC1 inference; free-credit sub-aggregates;
  post hoc pre-trend controls.

The full write-up is in [`paper/paper.md`](paper/paper.md). All tables (CSV and
Markdown) are in `results/tables/` and all figures in `results/figures/`.

## Limitations

Few informative events, so power is low (minimum detectable effects are reported
for every headline coefficient). Focus surprises use 30-day forecast windows and
cluster at cycle turning points, and the rate response halves once pre-trends are
controlled for. Data are monthly while decisions fall mid-month. IBC-Br is revised,
not real-time. Seasonality is handled with month dummies. The 2025 accounting break
limits any use of post-2024 delinquency data. There are many outcome×horizon tests.
The BCB replication is approximate.

## Reproduce

```bash
pip install -r requirements.txt
python run_all.py && python -m pytest -q
```

`run_all.py` downloads the raw data into `data/raw/` (git-ignored, about 25 s on
first run) and writes all of `results/`. Total runtime is about 75 s, plus about
10 s for the tests.
`python site/build_site.py` rebuilds the project page (`docs/index.html`) from `results/`.
`python run_all.py --refresh` forces a new download. BCB occasionally revises
recent data points, so a later download can move the last decimals.

## Repository layout

```
run_all.py            end-to-end pipeline
src/config.py         series codes, samples, horizons
src/data.py           downloads and caching (SGS, Olinda/Focus, Copom history)
src/surprises.py      meeting-level and monthly surprises
src/panel.py          monthly dataset
src/lp.py             local projections, HAC, LP-IV cumulative multiplier
src/analysis.py       pre-registered analysis, robustness, replication, tables
src/plots.py          figures
tests/                look-ahead, data-integrity and estimator tests
docs/design.md        pre-registered design (+ post hoc addendum)
paper/paper.md        short paper
results/              figures (PNG) and tables (CSV, MD)
```

## How this was built

Code and text were drafted with an AI assistant (Claude) under the author's
direction; the author defined the questions and directed the work.

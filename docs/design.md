# Design document (written before any estimation)

Status: frozen on 2026-12-29, before any local projection was estimated.
Anything not listed here is reported as robustness or exploratory work.

**What I had looked at when I wrote this.** (i) The BCB (2026) box I position the
project against. (ii) The meeting-level surprise series built by `src/surprises.py`:
the count of non-zero surprises and their dates. (iii) The raw delinquency series
around January 2025, to check for the accounting break. (iv) Which series exist,
how far back they go, and how they are scaled. I did not run any regression of
credit variables on surprises before freezing this document.

## 1. Question

How do Copom monetary policy *surprises* pass through to the credit market in
Brazil, and does the pass-through differ between households (PF, *pessoas
físicas*) and firms (PJ, *pessoas jurídicas*)? There are three outcomes:

1. average lending rates on new loans (price),
2. real new loans, *concessões* (quantity),
3. delinquency, the share of the loan book more than 90 days overdue (credit quality).

The BCB (2026) box covers (2) only, and only for free-credit sub-aggregates.
The contribution here is (a) an approximate replication of that box's
concessions result and (b) the extension to rates and delinquency, split by PF and PJ.

## 2. Identification

The shock is the part of each Copom decision that the Focus survey consensus did
not expect:

    s_m = target decided at meeting m − median Focus expectation for meeting m

The expectation comes from the Focus survey of professional forecasters, using the
per-meeting Selic expectations (Olinda resource `ExpectativasMercadoSelic`, field
`Reuniao` = `Rk/YYYY`) with `baseCalculo = 0` (all forecasts submitted in the
previous 30 days; this is the standard published statistic, and the 5-day base only
exists from 2021). I use the **last survey dated strictly before the first day of
the meeting**. All meetings in the sample last two days and the decision comes out
in the evening of the second day, so the cut-off is `Data < decision_date − 1 day`.
Ordinary meetings are numbered k = 1..8 within each calendar year, which gives the
`Rk/YYYY` key. There were no extraordinary meetings after 2010.

Identifying assumption: s_m is not correlated with other shocks to credit
conditions in the month of the meeting. It can fail in three ways. (i) Information
effects: a surprise hike can reveal bad news about inflation. (ii) Stale Focus
responses: the 30-day window includes old forecasts. (iii) News released between
the survey and the decision. These are discussed, not solved.

Monthly shock: s_t = sum of s_m over the meetings decided in month t, and 0 in
months without a meeting. Meetings where the decision matched the consensus enter
as zeros. They are informative observations, not missing ones.

Count at freeze time: 127 ordinary meetings from March 2011 to December 2026,
21 with a non-zero surprise (11 of +0.25 p.p., 8 of −0.25, 2 of −0.50). 111 of the
meetings and 19 of the non-zero surprises fall up to December 2024.

## 3. Data (all BCB open data; codes verified against the BCB catalogue)

| Variable | SGS code(s) | Transformation |
|---|---|---|
| Selic target (daily) | 432 | monthly average; monthly change Δi_t (end of month) |
| IPCA monthly % | 433 | control; deflator (index built by chaining) |
| IBC-Br, seasonally adjusted | 24364 | 100·Δlog, control |
| Lending rate total / PJ / PF (% p.a.) | 20714 / 20715 / 20716 | level, in p.p. |
| New loans total / PJ / PF (R$ mn) | 20631 / 20632 / 20633 | 100·log(nominal / IPCA index) |
| Delinquency 90+ total / PJ / PF (%) | 21082 / **21083 = PJ** / **21084 = PF** | level, in p.p. |

Credit series start in March 2011, which is when the current BCB methodology
begins. Seasonality in concessions (and in the other outcomes) is absorbed by
**calendar-month dummies for month t**. Given h, the change y_{t+h} − y_{t−1}
spans fixed calendar months, so month-of-t dummies remove deterministic
seasonality without using a two-sided filter.

## 4. Main specification (frozen)

For each outcome y and horizon h = 0, 1, …, 24:

    y_{t+h} − y_{t−1} = α_h + β_h s_t
                        + Σ_{l=1..3} [ γ_l Δy_{t−l} + δ_l Δi_{t−l} + θ_l π_{t−l} + φ_l Δlog IBC_{t−l} ]
                        + Σ_{m=2..12} μ_m 1[month(t)=m] + ε_{t+h}

- s_t is in p.p. Reported responses are β_h × 0.25, i.e. **per +25 bp surprise**.
- Controls: 3 lags of the outcome's own change, of the change in the Selic target,
  of IPCA monthly inflation, and of IBC-Br growth, plus month dummies.
  IBC-Br is revised data, not real-time data. This matters only for precision
  (the controls are not part of the identification), and it is noted as a limitation.
- **Main sample**: shock months from March 2011 (the first usable month is July 2011,
  because of the lags), with **outcome data up to 2024-12**. An observation (t, h)
  is used only if t + h ≤ 2024-12. This keeps every outcome before the
  CMN Resolution 4,966 accounting change of January 2025 (see §6). The same window is
  used for all outcomes so that rates, loans and delinquency are comparable.
- **Inference**: Newey–West HAC standard errors, Bartlett kernel, lag truncation
  L_h = h + 1. The bandwidth grows with h because the overlapping LP errors are at
  least MA(h). Bands: 68% (±1 s.e.) and 90% (±1.645 s.e.).
- **Headline numbers**: β_h at h ∈ {3, 6, 12, 24}, for the 9 main outcomes
  (3 variables × total/PF/PJ). There are 9 × 25 coefficients, so isolated
  "significant" horizons are expected by chance. No multiple-testing correction is
  applied, and I do not claim effects from isolated horizons.
- **Power**: with ~18 non-zero surprises, the bands will be wide. For each headline
  coefficient I report the minimum detectable effect at 80% power for a two-sided
  5% test, MDE = (1.96 + 0.84) × s.e.

## 5. Replication of BCB (2026) (concessions)

Approximate replication of the box's LP-IV *cumulative multiplier*
(Jordà and Taylor, 2025):

    Σ_{j=0..h} (y_{t+j} − y_{t−1}) = m_h Σ_{j=0..h} (i_{t+j} − i_{t−1}) + controls + u

i = the monthly average Selic target, instrumented by s_t. 2SLS, sample March 2011
to December 2025 as in the box, h ∈ {3, 6, 9, 12}, White (HC1) standard errors as in
the box, with HAC reported alongside. Controls: 3 lags of Δy, Δi and Δlog IBC-Br,
plus month dummies. The box uses seasonally adjusted series instead of dummies.
y = 100·log real concessions for these groups:

- PF long-term free credit = consignado total (20671) + non-consignado (20666)
  + acquisition of goods (20675) + leasing (20678);
- PJ long-term free credit = working capital total (20642) + acquisition of goods
  (20647) + leasing (20650);
- PF free total (20662) and PJ free total (20635). The box uses "PF free ex cash
  credit-card purchases", which I do not rebuild; PF free total is a stand-in.

I report the first-stage F (robust, single instrument). Differences from the box:
the instrument timing, the deseasonalisation method, the exact line definitions and
the controls. This is an *approximate* replication.

## 6. Delinquency and the 2025 accounting break

CMN Resolution 4,966/2021 and BCB Resolution 352/2023 took effect on 2025-01-01.
They changed provisioning and write-off rules, so defaulted loans stay on the book
longer. That mechanically raises the 90+ day ratio. The BCB (RPM, September 2025
box) estimates that ~70% of the 0.78 p.p. rise in delinquency up to June 2025 comes
from the rule change. The break is **gradual, not a one-off jump**. A raw-data
check shows +0.26 p.p. in January 2025 and then a steady climb. Handling:

- main sample: outcome data up to 2024-12 (all outcomes);
- robustness: extended sample to the latest observation (2026-11), adding two
  regime indicators 1[t+h ≥ 2025-01] and 1[t−1 ≥ 2025-01]. A level shift cannot
  fully absorb a gradual accounting effect, so this robustness check is flagged as
  fragile for delinquency.

## 7. Robustness list (pre-specified; all labeled as robustness)

R1. Exclude shock months in 2020–2021 (pandemic credit programmes and the moratoria).
R2. Extended sample to 2026-11, with the regime indicators from §6.
R3. Alternative regressor, *full decision*: the change in the target at each meeting.
    It is **not** a shock (it is mostly anticipated and endogenous), and it is shown only
    for contrast.
R4. Alternative regressor, *path surprise*: the change in the Focus median for the
    meeting four meetings ahead (about 6 months) between the pre-meeting survey and
    the last survey dated ≤ decision + 7 days. Exploratory. It is contaminated by
    news within the week and by stale 30-day responses.
R5. Placebos. (a) Time-shifted surprise: s_{t+12} in place of s_t, horizons
    h = 0..11 only, so every outcome is dated before the placebo shock.
    (b) Randomisation inference: the monthly surprise values are permuted across the
    months with a Copom meeting (1,000 draws, fixed seed), giving permutation
    p-values for the headline horizons.
R6. Sign symmetry: separate coefficients on s⁺ = max(s,0) and s⁻ = min(s,0),
    reported only as indicative given ~9 events per sign.
R7. Inference: lag-augmented LP with heteroskedasticity-robust (HC1) standard errors
    (Montiel Olea and Plagborg-Møller, 2021), adding 3 lags of s_t.
R8. Free-credit sub-aggregates: free-credit rates (20740 PF, 20718 PJ) and
    free-credit concessions (20662 PF, 20635 PJ), plus the long-term groups from §5,
    in reduced form.

## 8. What would count as a finding

- A sign-consistent response over a run of horizons whose 90% band excludes zero,
  that survives R1 and is not reproduced by the placebos R5.
- If the bands include zero, the result is reported as "not distinguishable from
  zero", together with the MDE, which says how large an effect the design could
  have detected.

---

## Addendum: deviations and post-hoc additions (written after seeing results)

Nothing in §1–§8 was changed after estimation. The items below were added later
and are labelled as post hoc wherever they appear.

1. **R9, pre-trend controls (post hoc).** The time-shifted placebo R5a failed.
   Surprises dated 12 months ahead "predict" falling delinquency, rising household
   loans and falling household rates in the preceding months. Copom surprises
   cluster at turning points of the policy cycle. So I added a variant of the main
   specification that also controls for the 12-month pre-shock changes
   y_{t−1} − y_{t−13} and i_{t−1} − i_{t−13}.
2. **Auxiliary Selic response (descriptive).** The same LP with the monthly average
   Selic target as the outcome. It shows how much the policy rate itself moves after
   a surprise. It is needed to interpret the size of the lending-rate response.
3. **Replication sensitivity (post hoc).** (a) STL seasonal adjustment in place of
   month dummies. (b) Controls in levels (lags of the Selic level, log IBC-Br and y),
   which is closer to the box's verbal description. (c) PJ long-term lines without
   revolving working capital (SGS 20641). The pre-registered replication in §5 is
   still the reference.
4. **Implementation details fixed while coding.** Credit series start in 2011-03,
   so with 3 lags of Δy the first usable shock month is 2011-07. The surprise of
   2011-04 therefore drops out of the credit regressions. In R1 the dropped months
   leave gaps that the HAC estimator treats as adjacent rows. This approximation is
   noted.
5. **PF − PJ gap regressions (post hoc).** Overlapping bands are not a test of a
   difference. So the main specification is also run with the household-minus-firm
   gap in each outcome as the dependent variable (`results/tables/posthoc_pf_minus_pj.md`).

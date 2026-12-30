# Copom Surprises and the Credit Market in Brazil: Lending Rates, New Loans and Delinquency for Households and Firms

*Short applied-econometrics paper. All data are public Banco Central do Brasil (BCB)
series, downloaded by the code in this repository (accessed 2026-12-29). The
analysis plan in `docs/design.md` was frozen before any estimation. Results added
after that are labelled post hoc.*

---

## Abstract

I estimate how unexpected Copom decisions pass through to the Brazilian credit
market. The shock is the Selic target decided at each meeting minus the median
Focus forecast for that meeting from the last survey before the meeting. From March
2011 to December 2026 there are 127 ordinary meetings, and only 21 of them surprised
the consensus. Monthly local projections on outcomes up to December 2024, before the
2025 accounting change, give three results. (i) Lending rates react quickly and
strongly. After a +25 bp surprise, the average rate on new loans is 0.6 p.p. higher
after three months and 2.3 p.p. higher after a year (90% CI 1.2–3.5). That is about
the size of the Selic's own response, because a surprise predicts the policy path
that follows. Household rates move more than firm rates in percentage points.
(ii) New loans show no detectable response in the first year. At two years real new
household loans are about 9% lower (90% CI −14 to −3), and the negative sign is
stable across specifications. (iii) Delinquency point estimates are positive and
rise with the horizon, to +0.1–0.3 p.p. at 24 months. But they are borderline under
HAC inference, not significant under randomisation inference, and a time-shifted
placebo fails for delinquency. I therefore do not read them as causal. An
approximate replication of the BCB's March 2026 box reproduces its negative
multiplier for household long-term credit, at a somewhat smaller size. It does not
reproduce the firm long-term result under my pre-registered specification. The
binding constraint throughout is statistical power. About 17 informative events
mean that the minimum detectable effect on new loans at one year is about 8%.

---

## 1. Introduction

When the Copom moves the Selic, does credit respond, and for whom? The question
matters for monetary policy, because the credit channel is one of the main ways
policy reaches spending. It also matters for banks, whose pricing, origination and
provisioning all depend on how fast borrowers feel the policy rate. Households and
firms borrow through very different products. Household lending mixes credit cards,
overdrafts, payroll-deducted loans and vehicle finance. Firms rely heavily on working
capital and on directed (earmarked) credit. So there is no reason to expect the same
pass-through for both.

The empirical difficulty is the usual one. The Copom reacts to the same conditions
that drive credit, so a regression of credit on the Selic confounds cause and
response. I follow a now-standard route and isolate the part of each decision that
professional forecasters did not expect (Kuttner, 2001; Gürkaynak, Sack and
Swanson, 2005). In Brazil the natural source of expectations is the BCB's Focus
survey, which collects forecasts for every upcoming Copom meeting. The shock is
the decided target minus the median Focus forecast for that meeting from the last
survey before the meeting. I trace its effects with local projections (Jordà,
2005).

This paper sits directly next to a recent BCB study. The March 2026 *Relatório de
Política Monetária* has a box that estimates the response of **new free-credit loans**
(*concessões*) to the Selic. It uses local projections with the Focus-based surprise
as an instrument (an LP-IV cumulative multiplier in the sense of Jordà and Taylor,
2025), on March 2011 to December 2025. The box finds significant negative effects
mainly for long-term lines: household long-term free credit falls by 3.7% over 12
months per 1 p.p. of Selic, and firm long-term free credit by about 6%. Short-term
and emergency lines show no significant response (BCB, 2026). The box does not study
delinquency. Lending-rate pass-through is covered separately by an earlier BCB box
and by Leigh and Xu (2025). I make two contributions: (a) an approximate,
independent replication of the box's concessions result with fully open code, and
(b) an extension of the same identification to lending rates and to delinquency,
split between households (PF) and firms (PJ).

The honest summary is that the price effect is clear, the quantity effect is slow
and imprecise, and the credit-quality effect cannot be established with the
available variation. With 17 non-zero surprises in the usable sample, most of them
±25 bp, this design is underpowered for loan quantities and delinquency. I report
minimum detectable effects next to every headline estimate so that a reader can see
what the design could and could not detect.

## 2. Related work

**Shocks from expectations.** Measuring monetary policy shocks as the gap between
decisions and market expectations goes back to Kuttner (2001), who used Fed funds
futures. Gürkaynak, Sack and Swanson (2005) showed that the expected *path* of
policy matters as much as the current decision. Romer and Romer (2004) built a
narrative alternative that removes the central bank's own forecasts. Nakamura and
Steinsson (2018) stressed that surprises can carry information about the central
bank's view of the economy ("information effects"). In that case a hawkish surprise
is partly good news about demand, which biases estimated effects toward zero or
even flips their sign. Gertler and Karadi (2015) used surprises as external
instruments in a VAR and showed that they move credit spreads. Stock and Watson
(2018) formalise the external-instrument (LP-IV and SVAR-IV) logic. Ramey (2016)
surveys the identification approaches.

**Local projections.** Jordà (2005) introduced LPs as a direct regression-based
estimator of impulse responses. Plagborg-Møller and Wolf (2021) show that LPs and
VARs estimate the same population responses. Montiel Olea and Plagborg-Møller
(2021) show that lag-augmented LPs allow simple heteroskedasticity-robust
inference. Herbst and Johannsen (2024) document small-sample bias in LPs when the
time dimension is short, which is the case here. Jordà and Taylor (2025) review the
method and define the cumulative multiplier used in the BCB box. Overlapping
long-horizon regressions have serially correlated errors, and I use Newey and West
(1987) standard errors with a bandwidth that grows with the horizon.

**Credit channel and credit risk.** Bernanke and Blinder (1992) and Bernanke and
Gertler (1995) set out why policy should move bank credit beyond the pure
interest-rate channel. On credit quality, Jiménez, Ongena, Peydró and Saurina (2014)
use Spanish loan-level data to show that lower policy rates induce banks to take on
more risk. This is one reason to expect a lagged, and possibly sign-ambiguous,
response of delinquency.

**Brazil.** Leigh and Xu (2025, IMF Working Paper 25/152) identify Brazilian policy
shocks from Focus forecast errors and estimate lending-rate pass-through. They find
about 70% aggregate pass-through after four months, near-complete pass-through to
market-based rates, and much less to government-directed credit. BCB (2026) is the
direct benchmark for new loans (above). For delinquency there is an important
measurement issue. CMN Resolution 4,966/2021 and BCB Resolution 352/2023 took effect
in January 2025. They change provisioning and write-off rules, so non-performing
loans stay on the books longer. The BCB attributes about 70% of the 0.78 p.p. rise in
the 90-day delinquency rate in the first half of 2025 to this change (BCB, 2025).
This is why my main sample ends in December 2024.

## 3. Data

All series are public and come from three BCB interfaces. The download script
`src/data.py` caches the raw responses.

**Copom decisions.** The meeting history (`historicotaxasjuros` endpoint of the BCB
website API) gives the meeting number, decision date, decided target and an
extraordinary-meeting flag. A test checks every decided target against the daily
Selic target series (SGS 432) a few days after the decision. There were no
extraordinary meetings after 2010, and every calendar year from 2011 to 2026 has
exactly eight ordinary meetings.

**Focus expectations.** The Olinda OData resource `ExpectativasMercadoSelic` reports,
for each survey date and each future meeting `Rk/YYYY`, the mean and median Selic
forecast. I use the standard 30-day statistic (`baseCalculo = 0`). The 5-day
statistic only starts in 2021.

**Credit and macro series (SGS).** The credit series cover:

- average interest rates on new loans: total (20714), firms (20715), households
  (20716);
- new loans (*concessões*): total (20631), firms (20632), households (20633);
- the 90-day delinquency rate on the loan book: total (21082), firms (21083),
  households (21084).

The SGS ordering is counter-intuitive here: 21083 is firms and 21084 is households.
I verified the codes against the catalogue titles, and a test confirms that each
total lies between its PF and PJ components. Controls and the deflator are IPCA
monthly inflation (433) and the seasonally adjusted IBC-Br (24364). For the
replication I also use the free-credit sub-aggregates listed in §5. All credit
series start in March 2011, the start of the current BCB methodology. New loans are
deflated by the IPCA and enter as 100 × log. Rates and delinquency enter in levels
(p.p.).

**The surprise series.** Figure 1 plots decisions against expectations. Of 127
meetings from March 2011 to December 2026, 21 surprised the consensus: 11 by
+25 bp, 8 by −25 bp and 2 by −50 bp. The Focus median sits on the 25 bp grid at
every meeting in this sample, so every surprise is a multiple of 25 bp. Up to
December 2024 there are 111 meetings and 19 non-zero surprises. Because of the lags,
the first usable shock month is July 2011. That removes the April 2011 surprise, and
the main regressions use 16–18 non-zero events depending on the horizon. Surprises
come in both signs and spread across the sample. They are visibly concentrated near
**turning points** of the policy cycle: the 2013 and 2021 tightening starts, the 2011
easing start, the January 2017 acceleration of cuts, and the 2016 decision to hold when a hike was expected. This
matters for interpretation in §6.

![Figure 1](../results/figures/fig1_surprises.png)

*Figure 1. Selic target decided at each meeting (line) and the Focus median for that
meeting from the last survey before the meeting (dots). Bottom panel: surprises.*

## 4. Method

**Shock.** For meeting m with first day d_m (the day before the announcement):

    s_m = target_m − median_Focus(meeting m | last survey dated < d_m).

Only information dated before the meeting enters. A test injects absurd forecasts
dated on and after every meeting's first day and checks that the surprise series
does not change. Monthly shocks s_t sum the meeting surprises within the month.
Months without a meeting, and meetings that matched the consensus, are zeros.

**Local projections.** For each outcome y and horizon h = 0, …, 24:

    y_{t+h} − y_{t−1} = α_h + β_h s_t + Σ_{l=1}^{3}(γ_l Δy_{t−l} + δ_l Δi_{t−l} + θ_l π_{t−l} + φ_l Δlog IBC_{t−l}) + month dummies + ε_{t+h}

i is the Selic target and π is monthly IPCA inflation. The month-of-t dummies absorb
seasonality: for a given h, the change spans fixed calendar months, so
deterministic seasonality is constant within each dummy cell. I report β_h × 0.25,
the response to a +25 bp surprise. The main sample uses shock months from July 2011
and only outcome data up to December 2024 (t + h ≤ 2024-12). The usable sample
therefore shrinks from 162 observations at h = 0 to 138 at h = 24.

**Inference.** Errors of overlapping h-step-ahead changes are at least MA(h), so I use
Newey–West standard errors with Bartlett kernel and lag truncation h + 1, and show
68% and 90% bands. Two alternatives are reported. (a) Lag-augmented LPs with HC1
standard errors (Montiel Olea and Plagborg-Møller, 2021). (b) Randomisation
inference: I permute the monthly surprise values across months that had a Copom
meeting 1,000 times and recompute β_h. This gives a finite-sample check that does not
rely on HAC asymptotics with ~17 effective events. It does assume that surprises are
exchangeable across meeting months, which the placebo results below call into
question.

**Power.** For each headline coefficient I report the minimum detectable effect
(MDE) at 80% power in a two-sided 5% test, 2.8 × s.e. It answers the question "how
large would the true effect have to be for this design to find it reliably?"

**Pre-registration.** The specification, horizons, controls, samples, inference and
robustness list were fixed in `docs/design.md` before estimation. Four additions
came after I saw results and are labelled post hoc: pre-trend controls (R9), the
household-minus-firm gap regressions, the descriptive response of the Selic itself,
and replication sensitivity checks.

## 5. Results

### 5.1 The policy rate itself

The Selic's own response explains the size of everything else. After a +25 bp
surprise, the monthly average Selic target is 0.11 p.p. higher in the same month,
0.65 p.p. after three months, 1.22 p.p. after six and 2.25 p.p. after twelve
(90% CI 1.40–3.11) (`results/tables/aux_selic_response.md`, Figure 10). A surprise is
therefore not a one-off 25 bp move. It marks the start of a policy cycle the market
had not priced: the consensus expected a pause and got the first hike of a cycle, or
the reverse. All responses below should be read as responses to "a surprise and the
policy path that typically follows it".

![Figure 2](../results/figures/fig2_irf_main.png)

*Figure 2 (key figure). Responses to a +25 bp Copom surprise, main sample. Dark band
68%, light band 90%, Newey–West HAC with lag h + 1.*

### 5.2 Headline estimates

**Table 1.** Response to a +25 bp surprise (main specification). The full table,
including h = 3 and observation counts, is in `results/tables/headline_main.md`.

| Outcome | h = 6 | h = 12 | h = 24 | MDE (h=12) |
|---|---|---|---|---|
| Lending rate, total (p.p.) | **0.98** [0.28, 1.69] | **2.33** [1.18, 3.48] | **3.14** [1.68, 4.61] | 1.96 |
| Lending rate, households | **1.19** [0.33, 2.05] | **2.75** [1.18, 4.32] | **3.92** [2.09, 5.75] | 2.67 |
| Lending rate, firms | **0.90** [0.39, 1.40] | **1.83** [1.11, 2.55] | 1.98 [0.74, 3.23] | 1.23 |
| New loans, total (real %) | 1.09 [−2.18, 4.35] | −0.67 [−5.52, 4.19] | −7.28 [−14.70, 0.13] | 8.27 |
| New loans, households | −0.59 [−3.54, 2.36] | −1.26 [−5.95, 3.42] | **−8.68** [−14.45, −2.91] | 7.98 |
| New loans, firms | 2.52 [−1.38, 6.41] | −0.46 [−5.99, 5.06] | −6.52 [−15.40, 2.36] | 9.41 |
| Delinquency 90+, total (p.p.) | 0.05 [−0.02, 0.12] | 0.07 [−0.03, 0.16] | 0.17 [0.03, 0.32] | 0.16 |
| Delinquency 90+, households | 0.02 [−0.08, 0.11] | 0.06 [−0.05, 0.17] | 0.13 [0.00, 0.26] | 0.19 |
| Delinquency 90+, firms | 0.05 [−0.03, 0.13] | 0.05 [−0.09, 0.18] | 0.28 [0.05, 0.51] | 0.23 |

*90% confidence intervals in brackets. Bold: 90% CI excludes zero and the
permutation p-value is ≤ 0.05.*

**Lending rates.** The pass-through is fast and precisely estimated. Rates on new
loans rise by 0.6 p.p. within three months for both households and firms, 2.3 p.p.
after a year on the total, and the response levels off after about 16 months. In
p.p. the household response (2.75 at h = 12) is larger than the firm response
(1.83). Measured against the Selic's own move (2.25 p.p. at h = 12), the ratios are
about 1.0 for the total, 1.2 for households and 0.8 for firms. Household rates sit at
30–60% p.a., so a pass-through above one in p.p. is not implausible: higher funding
costs come together with higher risk premia on unsecured household credit. In
free-credit rates the household response is even larger (4.3 p.p. at h = 12,
robustness table R8).
The firm response flattens after about 15 months.
These estimates agree with Leigh and Xu (2025) on fast pass-through. A direct
comparison of magnitudes would need my reduced-form responses converted into a
pass-through ratio, which is only the rough ratio above.

**New loans.** I cannot detect a response in the first year, and the design could
not have detected one smaller than about 8%. Point estimates are near zero, and
firms' new loans are even slightly positive in the first months. This is consistent
with the short-term, liquidity-type lines that BCB (2026) shows rising during
tightening. In the second year the estimates turn negative. At h = 24, real new
household loans are 8.7% lower (90% CI −14.5 to −2.9; permutation p = 0.01). The
total and firm responses are similar in size (−7.3% and −6.5%) but not
distinguishable from zero. In the long-term free-credit group for households, the
reduced-form response is −6.7% at 12 months and −13% at 24 months (R8), the same
pattern the BCB box finds. A delayed quantity response is economically plausible.
Origination of long-maturity loans (payroll, vehicles, working capital over 365 days)
reacts to the cumulative rise in rates, and that rise takes a year to build up
(§5.1).

**Delinquency.** All three point estimates are close to zero for a year and then
rise to +0.13–0.28 p.p. at h = 24. With HAC standard errors the 24-month estimates
are borderline significant (p = 0.05 total, 0.10 households, 0.04 firms). Under
randomisation inference they are not (p = 0.16, 0.36 and 0.07). The MDEs, 0.16–0.23
p.p. at h = 12 and 0.22–0.39 p.p. at h = 24, are large relative to typical monthly
movements in the series. For scale, the total delinquency rate ranged between 2.2% and
4.1% over 2011–2024. As §6 shows, the time-shifted placebo fails for
delinquency, so a causal reading is not warranted.

![Figure 3](../results/figures/fig3_pf_vs_pj.png)

*Figure 3. Households versus firms, 90% bands.*

### 5.3 Households versus firms

In p.p., household lending rates rise more than firm rates, and the gap widens with
the horizon (3.9 vs 2.0 at h = 24). Overlapping bands for two separate estimates are
not a test of their difference, so I also run the main specification with the
household-minus-firm gap as the outcome (post hoc,
`results/tables/posthoc_pf_minus_pj.md`). The rate gap widens by 1.0 p.p. at h = 12
(90% CI 0.06–1.90; p = 0.08) and 2.0 p.p. at h = 24 (CI 1.1–3.0). For new loans, the
household point estimates turn negative earlier while firm loans first rise. The gap
is −2.8% at h = 6 (CI −5.0 to −0.7), but this is an isolated horizon: at h = 12 and
24 the gap is not distinguishable from zero. For delinquency the gap is essentially
zero at every headline horizon. In short, the data separate households from firms
for *rates*, at horizons of a year or more. They cannot separate them for
*quantities* or *credit quality*.

### 5.4 Replication of BCB (2026)

I re-estimate the box's LP-IV cumulative multiplier on March 2011 to December 2025.
The Selic is instrumented with the surprise, the specification follows §5 of the
design, and the line definitions follow the box's footnotes (Table 2,
`results/tables/replication_bcb2026.md`, Figure 9). The first stage is reasonably
strong, with robust F between 12.4 and 14.3, close to the box's own Cragg–Donald
values of about 9–20.

**Table 2.** Cumulative multiplier, % change in real new loans per 1 p.p. of Selic
(HC1 s.e.)

| Group | h | This paper | BCB (2026) |
|---|---|---|---|
| PF long-term free credit | 6 | −2.08 (2.13) | −3.7 (2.1) |
| PF long-term free credit | 9 | −2.27 (1.50) | −3.9 (1.5) |
| PF long-term free credit | 12 | −2.35 (1.29) | −3.7 (1.7) |
| PJ long-term free credit | 6 | 0.39 (4.14) | −5.5 (2.9) |
| PJ long-term free credit | 12 | −0.24 (2.44) | −6.2 (1.9) |
| PJ free total | 12 | 0.95 (1.35) | −0.7 (1.6) |
| PF free total (BCB: ex cash card) | 12 | 0.11 (0.91) | −1.4 (1.5) |

For **household long-term credit** the replication works approximately. The sign
matches, the size is about two-thirds of the BCB's, and the estimates lie within
about one standard error of the box's. At h = 12 the effect is significant at 10%
(t = −1.8). For **firm long-term credit** the pre-registered replication finds
nothing (−0.2 vs −6.2). In a post hoc sensitivity check I seasonally adjust with STL
(Cleveland et al., 1990) and put the controls in levels, which is closer to the box's
description: lags of the Selic, of log IBC-Br and of the dependent variable. The
multipliers then move to −4.4 (PF) and −7.5 (PJ) at h = 12, close to the BCB's
numbers. But the first-stage F falls to about 5, a weak instrument
(`results/tables/replication_sensitivity_posthoc.md`). Removing revolving working
capital from the firm group does not change the pre-registered result. My reading is
that the household long-term result is reasonably robust to these choices. The firm
long-term result depends on how trends and seasonality are modelled, and on a
specification in which the instrument is weak in my implementation. The remaining
differences (exact instrument timing, the BCB's seasonal adjustment, its exact
groups) mean this is an *approximate* replication. Without the box's code I cannot
pin down the source of the gap.

![Figure 9](../results/figures/fig9_replication_bcb.png)

## 6. Robustness

Results are in `results/tables/robustness_summary.md` and Figures 4–7.

**R1, excluding the 2020–2021 shock months** (pandemic credit programmes and
moratoria). This removes 4 of the 18 events. Rate responses get slightly larger
(total 2.5 p.p. at h = 12). New-loan responses become more negative, and their 90% CIs
exclude zero for all three aggregates at h = 24 (total −10.2%, households −10.9%,
firms −10.4%). Delinquency at h = 24 rises a little (total +0.26).

**R2, extended sample to November 2026**, with crude regime indicators for the 2025
accounting change. The estimates are almost unchanged. A level indicator cannot
absorb a gradually accumulating accounting effect, so this check is weak for
delinquency and is shown only for completeness. The raw delinquency rate rises from
3.1% in December 2024 to 5.2% in November 2026 (Figure 8). The BCB attributes most of
the early part of that rise to the rule change.

**R3, full decision (not a shock).** Using the whole change in the target gives much
smaller rate responses per 25 bp (0.95 p.p. at h = 12) with tight bands. That is what
one expects when most of a decision is anticipated and already priced. It is shown
only for contrast: anticipated decisions are endogenous.

**R4, path surprise (exploratory).** I also use the revision in the Focus median for
the meeting four meetings ahead, from just before to one week after the decision.
Rate responses per 25 bp of revision are positive (0.6 p.p. at h = 12). The
revision correlates 0.67 with the surprise, and the measure is contaminated by
within-week news and stale 30-day responses.

**R5a, time-shifted placebo (fails).** I replace s_t with the surprise 12 months
later, s_{t+12}, and look only at horizons where the outcome window ends before that
placebo shock. The placebo "effects" should be zero. They are for firm rates and firm
loans, but not elsewhere. Future hawkish surprises are preceded by significantly
*falling* delinquency (total −0.23 p.p. at h = 11, 90% CI −0.32 to −0.14), by
*rising* household loans (+5.5%) and, at short horizons, by falling household
rates. This is the turning-point pattern of §3: hawkish surprises tend to come after
a period of easing and credit expansion. So surprises are not independent of the
credit cycle. Mean reversion after a turning point can produce a positive delinquency
"response" even with no causal effect. This is the main reason I do not interpret the
delinquency estimates causally.

**R9, pre-trend controls (post hoc, added because R5a failed).** Adding the 12-month
pre-shock changes in the outcome and in the Selic as controls has three effects.
(a) The rate responses roughly halve, and at h ≥ 6 their 90% bands now include
zero (total 1.3 p.p. at h = 12, CI −0.3 to 2.9). The pre-trend controls are strongly collinear
with the surprise, which inflates standard errors. (b) New-loan responses become
*more* negative and more precise at two years (total −12.6%, CI −19.6 to −5.7).
(c) Delinquency responses barely change for the total (0.13 at h = 24, not
significant). They stay significant only for firms at h = 24 (+0.36, CI 0.11–0.62).
So the sign of the rate response is robust, but its size depends on how much of it
is attributed to the cycle already under way. The negative two-year quantity
response is, if anything, reinforced.

**R5b, randomisation inference.** The permutation p-values confirm the rate
responses (p ≤ 0.03 at every headline horizon except firms at h = 24, p = 0.11) and
the household new-loan response at h = 24 (p = 0.01). They do not support the
delinquency responses. At h = 24 the permutation spread is 1.1–1.9 times the HAC
standard error for delinquency, and about 1.5 times for rates. This warns that HAC
inference with ~17 events can be optimistic. Rates still pass the permutation test
because their point estimates are large.

**R6, sign symmetry (indicative only, ~8–9 events per sign).** Rate responses are
positive for both hawkish and dovish surprises, larger for hawkish ones (3.0 vs
1.9 p.p. at h = 12 for the total). The two-year fall in new loans is driven by
hawkish surprises (−15% vs −2.8%). With so few events, none of these differences
should be taken as evidence of asymmetry.

**R7, lag-augmented LP with HC1 standard errors.** Point estimates and conclusions
are unchanged.

## 7. Limitations

1. **Power.** The effective sample has 16–18 non-zero surprises, almost all ±25 bp.
   The bands for quantities and delinquency are wide. The MDE for new loans at one
   year is about 8%, which is larger than most plausible effects of a single 25 bp
   surprise. Null results for quantities in the first year are "absence of evidence",
   not evidence of absence.
2. **Identification.** Focus-based surprises use 30-day forecast windows that include
   stale forecasts. They miss news between the survey and the decision. They may
   carry information effects. And, as R5a shows, they cluster at turning points of
   the cycle. The rate result survives controls for pre-trends in sign but not in
   size.
3. **Monthly timing.** Decisions fall mid-month while credit data are monthly flows
   or averages, so h = 0 mixes pre- and post-decision days.
4. **Revised activity data.** IBC-Br is used as revised, not real-time. It enters
   only as a control.
5. **Seasonality** is handled with month dummies rather than official seasonal
   adjustment. Working-day effects are not modelled.
6. **Delinquency measurement.** The 2025 accounting change limits any analysis that
   uses data after 2024. The main sample avoids it, at the cost of losing the
   2025–2026 data and the surprises of June 2025 and November 2026.
7. **Multiple comparisons.** There are 9 outcomes × 25 horizons. Isolated significant
   horizons are expected by chance. I only interpret runs of horizons that also pass
   the permutation test.
8. **Small-sample LP bias** (Herbst and Johannsen, 2024) is not corrected.

## 8. Conclusion

Copom surprises reach lending rates quickly and roughly in proportion to the policy
path they trigger. In percentage points, household rates react more than firm
rates. Quantities follow with a lag of more than a year. The clearest evidence is a
fall in household new loans at two years, consistent with the BCB's finding that
long-term lines carry the quantity response. For delinquency, the data do not allow
a causal statement. Point estimates point to a modest rise of 0.1–0.3 p.p. two years
after a hawkish surprise, but they are not robust to randomisation inference, and the
placebo shows that surprises are correlated with the pre-existing credit cycle. A
convincing answer for credit quality needs more shocks than Brazil's 17 informative
meetings provide. Higher-frequency surprises from DI futures around announcements
would help, as would cross-sectional variation from loan-level data. Both are
natural next steps.

## References

Banco Central do Brasil (2025). "Impacto na taxa de inadimplência decorrente das novas
regras de contabilização de instrumentos financeiros." Box, *Relatório de Política
Monetária*, September 2025.
https://www.bcb.gov.br/content/ri/relatorioinflacao/202509/rpm202509b6p.pdf

Banco Central do Brasil (2026). "Política monetária e o canal de crédito: resposta das
concessões bancárias a mudanças na taxa Selic." Box, *Relatório de Política
Monetária*, March 2026, pp. 51–54.
https://www.bcb.gov.br/content/ri/relatorioinflacao/202603/rpm202603b4p.pdf

Bernanke, B. S., and A. S. Blinder (1992). "The Federal Funds Rate and the Channels of
Monetary Transmission." *American Economic Review* 82(4): 901–921.

Bernanke, B. S., and M. Gertler (1995). "Inside the Black Box: The Credit Channel of
Monetary Policy Transmission." *Journal of Economic Perspectives* 9(4): 27–48.

Cleveland, R. B., W. S. Cleveland, J. E. McRae, and I. Terpenning (1990). "STL: A
Seasonal-Trend Decomposition Procedure Based on Loess." *Journal of Official
Statistics* 6(1): 3–73.

Gertler, M., and P. Karadi (2015). "Monetary Policy Surprises, Credit Costs, and
Economic Activity." *American Economic Journal: Macroeconomics* 7(1): 44–76.

Gürkaynak, R. S., B. Sack, and E. T. Swanson (2005). "Do Actions Speak Louder Than
Words? The Response of Asset Prices to Monetary Policy Actions and Statements."
*International Journal of Central Banking* 1(1): 55–93.

Herbst, E. P., and B. K. Johannsen (2024). "Bias in Local Projections." *Journal of
Econometrics* 240(1): 105655.

Jiménez, G., S. Ongena, J.-L. Peydró, and J. Saurina (2014). "Hazardous Times for
Monetary Policy: What Do Twenty-Three Million Bank Loans Say About the Effects of
Monetary Policy on Credit Risk-Taking?" *Econometrica* 82(2): 463–505.

Jordà, Ò. (2005). "Estimation and Inference of Impulse Responses by Local
Projections." *American Economic Review* 95(1): 161–182.

Jordà, Ò., and A. M. Taylor (2025). "Local Projections." *Journal of Economic
Literature* 63(1): 59–110.

Kuttner, K. N. (2001). "Monetary Policy Surprises and Interest Rates: Evidence from the
Fed Funds Futures Market." *Journal of Monetary Economics* 47(3): 523–544.

Leigh, D., and R. Xu (2025). "Monetary Policy Transmission to Lending Rates: Evidence
from Brazil." IMF Working Paper WP/25/152.

Montiel Olea, J. L., and M. Plagborg-Møller (2021). "Local Projection Inference Is
Simpler and More Robust Than You Think." *Econometrica* 89(4): 1789–1823.

Nakamura, E., and J. Steinsson (2018). "High-Frequency Identification of Monetary
Non-Neutrality: The Information Effect." *Quarterly Journal of Economics* 133(3):
1283–1330.

Newey, W. K., and K. D. West (1987). "A Simple, Positive Semi-Definite,
Heteroskedasticity and Autocorrelation Consistent Covariance Matrix." *Econometrica*
55(3): 703–708.

Plagborg-Møller, M., and C. K. Wolf (2021). "Local Projections and VARs Estimate the
Same Impulse Responses." *Econometrica* 89(2): 955–980.

Ramey, V. A. (2016). "Macroeconomic Shocks and Their Propagation." In J. B. Taylor and
H. Uhlig (eds.), *Handbook of Macroeconomics*, Vol. 2A, 71–162. Elsevier.

Romer, C. D., and D. H. Romer (2004). "A New Measure of Monetary Shocks: Derivation and
Implications." *American Economic Review* 94(4): 1055–1084.

Stock, J. H., and M. W. Watson (2018). "Identification and Estimation of Dynamic Causal
Effects in Macroeconomics Using External Instruments." *Economic Journal* 128(610):
917–948.

---

### Appendix figures

![Figure 4](../results/figures/fig4_robustness.png)
*Figure 4. Robustness: main 90% band and point estimates under R1, R2, R7 and R9.*

![Figure 5](../results/figures/fig5_alt_regressors.png)
*Figure 5. Alternative regressors: full decision (R3, not a shock) and path surprise
(R4, exploratory).*

![Figure 6](../results/figures/fig6_placebo_lead.png)
*Figure 6. Time-shifted placebo (R5a): surprise dated 12 months after the start of the
outcome window.*

![Figure 7](../results/figures/fig7_permutation.png)
*Figure 7. Randomisation inference at h = 12.*

![Figure 8](../results/figures/fig8_delinquency_break.png)
*Figure 8. Delinquency rates and the January 2025 accounting change.*

![Figure 10](../results/figures/fig10_selic_path.png)
*Figure 10. Auxiliary: response of the Selic target itself.*

# DCF formulas (Damodaran, *The Little Book of Valuation*)

The PDF prints its equations as images, so they are restated here in plain text. Notation:
r = discount rate, g = growth rate, t = tax rate, n = number of years.

## Contents
1. Time value building blocks
2. Cash flows (FCFE, FCFF, reinvestment)
3. Discount rates (CAPM, levered beta, cost of debt, cost of capital)
4. Growth (fundamental growth, sales-to-capital)
5. Terminal value
6. Discounting with changing discount rates
7. From operating assets to value per share
8. Failure and distress adjustment
9. Value of control
10. Financial service firms (DDM, FCFE, excess return)
11. Intangibles (R&D capitalization)
12. Multiples implied by DCF

---

## 1. Time value building blocks

- Present value of a single cash flow: `PV = CF_n / (1 + r)^n`
- Annuity (constant CF for n years): `PV = CF × [1 − 1/(1+r)^n] / r`
- Growing annuity: `PV = CF_0 × (1+g) × [1 − ((1+g)/(1+r))^n] / (r − g)`
- Perpetuity: `PV = CF / r`
- Growing perpetuity: `PV = CF_1 / (r − g)`, where `CF_1 = CF_0 × (1+g)`. Requires g < r, and in practice g ≤ the nominal growth rate of the economy.

## 2. Cash flows

**Augmented dividends** = dividends + stock buybacks (average buybacks over several years, because they are lumpy).

**Free cash flow to equity (potential dividends)**
```
FCFE = Net income
     + Depreciation & amortization
     − Capital expenditures
     − Change in non-cash working capital
     + (New debt issued − Debt repaid)
```
"Owner's earnings" (Buffett) = the FCFE before the net debt cash flows.

**Free cash flow to the firm (unlevered)**
```
FCFF = EBIT × (1 − t)
     − (Capital expenditures − Depreciation)
     − Change in non-cash working capital
     = EBIT(1 − t) − Reinvestment
     = EBIT(1 − t) × (1 − Reinvestment rate)
```
- Reinvestment = net capex + change in non-cash working capital (+ acquisitions, + capitalized R&D net of amortization)
- Reinvestment rate = Reinvestment / EBIT(1 − t). It can exceed 100% for a fast-growing firm, or be negative for a firm that is shrinking.
- Tax in FCFF is computed as if all operating income were taxed (no interest tax shield). The tax benefit of debt is in the cost of capital.

## 3. Discount rates

**Cost of equity (CAPM)**
```
Cost of equity = Risk-free rate + Levered beta × Equity risk premium
```

**Bottom-up beta.** Use the unlevered sector beta, or a value-weighted average across the firm's businesses, then relever it:
```
Levered beta = Unlevered beta × [1 + (1 − marginal tax rate) × (D/E)]
```
D/E uses market values.

**Cost of debt**
```
Pre-tax cost of debt  = Risk-free rate + Default spread (+ country default spread, if applicable)
After-tax cost of debt = Pre-tax cost of debt × (1 − marginal tax rate)
```
- Get the default spread from the actual bond rating. If the firm has no rating, use a synthetic rating from interest coverage = EBIT / interest expense (`scripts/dcf.py wacc` has the lookup table).
- Use the marginal tax rate here, not the effective rate.

**Cost of capital**
```
Cost of capital = Cost of equity × E/(D+E) + After-tax cost of debt × D/(D+E)
```
Use market-value weights. Book value of debt is the usual practical proxy for its market value. Include lease liabilities in debt.

**Converting a cost of capital between currencies**
```
Cost in currency B ≈ (1 + Cost in currency A) × (1 + Inflation_B)/(1 + Inflation_A) − 1
```
For small inflation differences, adding the inflation differential is close enough. Example: a US-dollar cost of capital plus 2% when rupee inflation is 2% higher.

## 4. Growth

**Fundamental (sustainable) growth when margins are stable**
```
Expected growth in operating income = Reinvestment rate × Return on capital (ROIC)
Expected growth in net income       = Retention ratio × Return on equity (ROE)
```
- ROIC = EBIT(1 − t) / (Book debt + Book equity − Cash)
- ROE = Net income / Book equity

**When margins are changing:** forecast revenue growth and operating margins separately, then tie reinvestment to the revenue change:
```
Reinvestment_t = (Revenue_{t+lag} − Revenue_{t+lag−1}) / Sales-to-capital ratio
```
The book uses lag = 1, so year t's reinvestment funds the revenue growth in year t+1. Use a longer lag for businesses with long build times.

## 5. Terminal value

**Going concern (perpetual growth)**
```
Terminal value_n = FCFF_{n+1} / (Stable cost of capital − g)
FCFF_{n+1}       = EBIT_{n+1}(1 − t) × (1 − g / Stable ROC)
```
The stable reinvestment rate is g / ROC.

Three constraints:
1. g ≤ the economy's nominal growth rate. In practice, g ≤ the risk-free rate.
2. In stable growth, the firm takes on stable-firm characteristics: beta moves toward 1 (or the industry average), the debt ratio rises to industry norms, and the cost of capital falls toward the market median.
3. Reinvestment must be consistent with the growth rate (reinvestment rate = g/ROC). If ROC equals the cost of capital, growth adds no value. If ROC exceeds the cost of capital, the excess return must be sustainable (brand, network effects) and should be modest.

**Liquidation value** is the alternative for firms with finite lives and marketable assets. It is conservative.

For equity models, use the same structure with FCFE or dividends, the cost of equity, and `payout = 1 − g/ROE`.

## 6. Discounting with changing discount rates

When the cost of capital varies by year, discount with the cumulative factor:
```
PV(CF_t) = CF_t / [(1+r_1)(1+r_2)…(1+r_t)]
PV(TV)   = TV_n / [(1+r_1)…(1+r_n)]
```
Do not use `(1 + r_t)^t`.

## 7. From operating assets to value per share (FCFF models)

```
  Value of operating assets
+ Cash and marketable securities          (include IPO / fresh equity proceeds if raising now)
+ Cross-holdings / non-operating assets   (minority stakes in other firms, at market or estimated value)
− Debt (interest-bearing, short + long term, + lease liabilities)
− Minority interests (estimated market value of the share of consolidated subsidiaries you don't own)
− Other claims (underfunded pensions, expected litigation costs)
= Value of equity
− Value of employee options outstanding   (option-pricing value, NOT treasury-stock dilution)
= Value of common equity
÷ Shares outstanding today, including restricted stock units
= Value per share
```
- Do not add expected future share issuance. The negative cash flows that would trigger the issuance already reduce the value.
- Treat stock-based compensation as an operating expense in EBIT.
- With dual-class shares, voting shares trade at a premium of roughly 5–10% (US) over non-voting shares. Adjust if the traded class is non-voting.

## 8. Failure and distress adjustment

```
Adjusted value = DCF going-concern value × (1 − p_fail) + Distress sale proceeds × p_fail
```
- Young firms: base p_fail on sector survival statistics, adjusted for cash, access to capital and management. Distress proceeds are often expressed as a fraction (for example 50%) of going-concern value.
- Declining or distressed firms: take p_fail from the bond rating's cumulative default rate (see `inputs-guide.md`). Distress proceeds are a percentage of book value of assets, or of fair value for intangible-heavy firms.
- If the distress proceeds plus cash are less than debt, equity receives 0 in the failure scenario.
- Handle failure risk with this adjustment. Do not also raise the discount rate for it.

## 9. Value of control (mature firms)

```
Value of control = Optimal value − Status quo value
Expected value   = Status quo value + P(management change) × (Optimal value − Status quo value)
```
Compare the market price with the expected value, not only with the status quo value.

## 10. Financial service firms

**Stable dividend discount model**
```
Value per share = DPS_1 / (Cost of equity − g)
```

**Two-stage:** PV of dividends during high growth + PV of terminal price, with:
```
g = ROE × (1 − Payout ratio)               (consistency link)
Stable payout = 1 − g_stable / ROE_stable
Terminal price = EPS_{n+1} × Stable payout / (k_e − g_stable)
```

**Implied cost of equity from sector pricing** (stable-growth P/BV):
```
P/BV = (ROE − g) / (k_e − g)   →   k_e = g + (ROE − g) / (P/BV)
```

**FCFE with regulatory capital as reinvestment**
```
FCFE = Net income − Increase in regulatory (Tier 1) capital
Increase in regulatory capital = Target capital ratio × Risk-adjusted assets_t − Capital_{t−1}
```

**Excess return model**
```
Value of equity = Book equity today + PV of (ROE − k_e) × Book equity, summed over all future periods
```

## 11. Intangibles: capitalizing R&D (or brand advertising, customer acquisition, training)

Using amortizable life N and straight-line amortization:
```
Research asset = Σ_{i=0..N−1} R&D_{−i} × (1 − i/N)
Amortization this year = Σ_{i=1..N} R&D_{−i} / N
Adjusted EBIT = Reported EBIT + Current R&D − Amortization
Adjusted invested capital / book equity = reported + Research asset
```
In forecasts, net R&D (current R&D − amortization) is part of reinvestment. Typical lives: about 10 years for pharma, about 3 years for software and internet firms.

## 12. Multiples implied by DCF (stable growth)

```
PE         = Payout × (1 + g) / (k_e − g)
P/BV       = ROE × Payout × (1 + g) / (k_e − g)
P/Sales    = Net margin × Payout × (1 + g) / (k_e − g)
EV/FCFF    = (1 + g) / (WACC − g)
EV/Sales   = After-tax operating margin × (1 − Reinvestment rate) × (1 + g) / (WACC − g)
```
Companion variables, meaning the fundamental that most drives each multiple:

| Multiple | Companion variable | Looks cheap when |
|---|---|---|
| PE | expected EPS growth | low PE with high growth |
| P/BV | ROE | low P/BV with high ROE |
| P/S | net margin | low P/S with high net margin |
| EV/EBITDA | reinvestment rate | low EV/EBITDA with low reinvestment needs |
| EV/Invested capital | ROIC | low EV/IC with high ROIC |
| EV/Sales | after-tax operating margin | low EV/Sales with high margin |

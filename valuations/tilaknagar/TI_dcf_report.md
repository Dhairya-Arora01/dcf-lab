# Tilaknagar Industries (NSE: TI): DCF valuation as of 14 Dec 2026

*Produced with the draft `dcf` skill. ₹ crore unless stated; per-share figures in ₹.*

## Bottom line

| | Value per share | vs. price ₹574 |
|---|---|---|
| Base case | **≈ ₹307** | ~47% below the price; the price is ~1.9x value |
| Story range | ₹150 (bear) to ₹455 (management guidance) | |

The market price is reached only if Tilaknagar delivers its own guidance in full (17% revenue growth for 4 years and a 17% operating margin) **and** its cost of capital falls to about 9.8%. Of the five stories tested, only "blue sky" (20% growth, 19% margin) clears the price.

The value is most sensitive to two things:
- how long mid-teens growth can last now that Imperial Blue is part of the business
- whether the 16–18% EBITDA margin target survives input-cost inflation

## The story

Tilaknagar is now a two-brand Indian spirits company:

| Brand | Category / position | Scale |
|---|---|---|
| Mansion House | Brandy, leader in the South | |
| Imperial Blue | Top-5 whisky by volume, bought from Pernod Ricard for ₹3,442 cr; economic ownership from 1 Dec 2025 | ~2 mn cases/month |

- **Scale:** the combined business runs at ~₹4,150 cr of annualised revenue on ~36 mn cases a year (8.9 mn cases in Q2 FY27, NSR ₹1,174/case).
- **Funding:** a ₹2,100 cr term loan plus ~₹2,295 cr of preferential equity and warrants.

**Base story.** Volume growth is mid-to-high single digit, plus ~2% a year of price and mix. Some premiumisation and expansion into new states lifts revenue growth to ~13% for four years. After that, growth fades to India-level nominal growth. Margins recover from the current input-cost squeeze to a 15.5% EBIT margin, i.e. ~16.5–17% EBITDA, the middle of guidance. Over time the company deleverages, as the A rating upgrade suggests.

**3P test**
- **Possible and plausible:** both brands have long histories and distribution in place.
- **Probable for the base case.** Management's "mid-to-high-teens revenue growth" is less certain, because:
  - mainstream whisky in India is mature
  - state excise and pricing are set by regulators
  - United Spirits and Radico are fighting for the same premiumisation shift

## Inputs

| Input | Value | Source / reasoning |
|---|---|---|
| Base revenue | ₹4,150 cr | H1 FY27 annualised (Q1 ₹1,046 + Q2 ₹1,035, Screener). TTM ₹3,653 cr understates it because it includes only ~10 months of Imperial Blue. |
| Year-1 margin | 13.0% EBIT | Q2 EBITDA 14.1–14.3% (hit by ~₹25 cr/qtr of glass/ENA inflation), minus ~1% underlying depreciation. Brand amortisation (~₹33 cr/qtr, non-cash) is excluded. |
| Revenue growth | 11% → 13% (yrs 2–5) → 5% by yr 10 | Guidance: FY27 high-single to low-double-digit volume growth plus ~2% price/mix, then "mid-to-high teens" revenue growth. Haircut because guidance is an opinion source. |
| Target EBIT margin | 15.5% by yr 5 | FY29 EBITDA guidance 16–18%, of which ~1 pt depends on the UK FTA. US alcoholic beverages earn 22.8% pre-tax (Damodaran, Jan 2026), but Indian mass spirits earn less. |
| Tax | 0% → 25.17% | ~0% historically (carried-forward losses). Assumes the Imperial Blue brand is tax-depreciable at 25% WDV. **Verify in the FY26 annual report.** |
| Sales-to-capital (incremental) | 3.0 | The brand is a sunk cost. Growth needs working capital (~65 net WC days) and little capex. The ROIC path, 11.8% → 17.8%, looks reasonable. |
| Risk-free rate (INR) | 5.31% | India 10Y G-sec 7.18% (Nov 2026) minus India default spread 1.87% (Damodaran, Jan 2026) |
| ERP | 7.08% | India total ERP (Damodaran, Jan 2026); revenue is almost entirely Indian |
| Beta | unlevered 0.75 → levered 0.84 | US alcoholic beverages 0.63 (cash-corrected, Jan 2026), raised for an emerging-market small cap |
| Cost of debt | 10.5% pre-tax | Observed ~12.5% annualised on gross debt; the CRISIL upgrade to A (Nov 2026) should lower it |
| Cost of capital | 10.78% → 10.25% | Market-value weights: debt is 13.4% of capital |
| Stable state | g 5%, ROC 13% | g is below the INR risk-free rate. ROC above the cost of capital reflects a modest brand moat. |
| Failure probability | 0% | A-rated, positive outlook, net debt/EBITDA guided below 1x by FY29 |
| Bridge | cash ₹128 cr + warrant balance ₹170 cr; investments ₹40 cr; debt ₹2,208 cr; 25.4 cr shares | Sep-26 balance sheet. See the warrant estimate below. |

**Warrant estimate.** About 0.6 cr of the 4.57 cr warrants issued at ₹382 appear still unconverted. I estimated this from the change in equity capital, then treated those warrants as converted: their 75% balance (₹286.50 each) is added to cash and the shares to the share count.

## Valuation

| Item | ₹ crore |
|---|---|
| PV of FCFF, years 1–10 | 3,869 |
| PV of terminal value (60% of the total) | 5,788 |
| **Operating assets** | **9,658** |
| + Cash & investments, incl. warrant proceeds | 338 |
| − Debt | 2,208 |
| **Equity** | **7,788** |
| ÷ 25.4 cr shares | **₹307/share** |

The full year-by-year table is in `TI_dcf_output.md`.

## Alternative stories, and what the price implies

| Story | Growth (yrs 2–5) | EBIT margin | WACC | Value/share |
|---|---|---|---|---|
| Bear: competition and inflation stick | 9% | 13% | 11.3% | ₹151 |
| **Base** | 13% | 15.5% | 10.8% | **₹307** |
| Management guidance | 17% | 17% | 10.8% | ₹455 |
| Guidance plus lower risk | 17% | 17% | 9.8% | ₹556 |
| Blue sky | 20% | 19% | 9.8% | ₹745 |

To justify ₹574, the guidance case has to play out with no slippage and with a lower discount rate. Even then, year-10 revenue would be ~₹13,900 cr, about 3.3x today's.

The WACC × stable-growth grid shows that even a 9.8% WACC with 6% perpetual growth gives only ~₹450 under base operating assumptions.

## Risks, biases, and what would change the story

- **Upside triggers:**
  - margins reaching 17%+ by FY28 as input costs ease or price increases land
  - UK FTA benefits
  - Imperial Blue regaining share
  - faster deleveraging, which cuts the cost of capital
- **Story breaks:**
  - state excise or pricing shocks
  - collection problems, such as the ~₹550 cr owed by Telangana
  - Imperial Blue losing share after the Pernod transition
- **Data caveats:**
  - The warrant count, the brand's tax deductibility, and lease liabilities are not verified against primary filings.
  - The risk-free rate is the November 2026 reading.
  - The ERP and beta are Damodaran's January 2026 figures.
- **Bias check:** the stock has run up close to its 52-week high, and part of my haircut to guidance is deliberate skepticism toward management forecasts. Readers who trust the guidance should anchor on the ₹455–556 range.

*This is an educational estimate based on public information and stated assumptions, not investment advice.*

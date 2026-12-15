# Estimating DCF inputs

How to get each number, where to find it, and the sanity ranges the book gives. Each input should be traceable to a source (a filing, a data page, or a stated assumption) and to a part of the company's story.

## Contents
1. Data sources
2. Base-year numbers (cleaning the financials)
3. Risk-free rate
4. Equity risk premium (and country risk)
5. Beta
6. Cost of debt and synthetic ratings
7. Tax rates
8. Cost of capital: sanity ranges
9. Revenue growth
10. Operating margins
11. Reinvestment (sales-to-capital)
12. Stable-growth (terminal) inputs
13. Failure probability and default rates
14. Equity bridge items
15. Historical anchors from the book

---

## 1. Data sources

Prefer **information sources** (filings, statements) over **opinion sources** (sell-side reports, pundits).

| Need | Where |
|---|---|
| Revenues, EBIT, tax, D&A, capex, working capital, debt, leases, cash, shares, options, RSUs, NOLs, minority interests, cross-holdings | Latest 10-K / annual report and 10-Q (US: SEC EDGAR). For other markets, the exchange filings or the company's investor-relations site. Use trailing 12 months (TTM) for flow items and the latest balance sheet for stock items. |
| Industry unlevered betas, operating margins, sales-to-capital, ROIC, cost of capital by industry (US, Europe, Emerging, Japan, Global) | Aswath Damodaran's data page: `https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datacurrent.html` (updated each January, some series mid-year) |
| Implied equity risk premium (US), country risk premiums, default spreads by rating | Damodaran's ERP and country-risk pages (same site, `ctryprem.html`, `ratings.html`, `implpr.html`) |
| Risk-free rate | 10-year government bond yield in the currency of the cash flows (US Treasury, or local currency bond minus that sovereign's default spread) |
| Market price, shares outstanding, market cap | Exchange or a financial data site, on the valuation date |
| Bond rating | S&P / Moody's / Fitch (from the company's IR page or news) |

If web access is unavailable, ask the user for the specific missing numbers. Don't invent them. State every number's source and date in the report.

## 2. Base-year numbers (cleaning the financials)

- Use **TTM** revenue and EBIT when the latest annual report is stale.
- **Operating income should be operating.** Add back one-off items (goodwill impairments, restructuring) only if they truly won't recur. Keep stock-based compensation as an expense.
- **Leases:** treat lease liabilities as debt. IFRS 16 and ASC 842 already put them on the balance sheet. Under older standards, convert operating-lease commitments to debt and add back the lease interest to EBIT.
- **R&D and other intangibles:** for tech, pharma and brand-heavy firms, capitalize R&D (`scripts/dcf.py rnd`). This changes EBIT, margins, invested capital and ROIC.
- **Cyclical and commodity firms:** normalize the base year. Use the average margin over a full cycle (5–10 years) applied to current revenue, or the sector-average margin. For a commodity producer, restate revenue at a normalized or futures commodity price.
- **Invested capital** = book equity + book debt (including leases) − cash, plus any capitalized R&D. It is used to sanity-check ROIC.

## 3. Risk-free rate

- Use the 10-year (or 30-year) government bond yield in the **same currency as the cash flows**.
- If the government has default risk (it is not AAA, or the local-currency rating is below AAA), subtract the sovereign default spread from the local bond yield.
- The risk-free rate also caps stable growth. Nominal growth of the economy ≈ expected inflation + real growth ≈ the risk-free rate in the long run.

## 4. Equity risk premium (and country risk)

- Prefer the **implied (forward-looking) ERP** for the US. Damodaran updates it monthly. The book uses about 5% (July 2023). The historical 1928–2022 premium of stocks over T-bonds was about 5.06%.
- Use a **mature-market ERP** (the US implied ERP) for developed markets. Add a **country risk premium** for riskier countries.
- A company's ERP should reflect **where it does business (revenue mix), not where it's incorporated**. Compute a revenue-weighted ERP across regions. KHC's was 5.67% and Alphabet's 6.31%, both higher than the US premium because of their foreign revenue.

## 5. Beta

- Avoid a single regression beta. It is backward-looking and noisy, especially for young firms and firms whose business has changed.
- Use a **bottom-up beta**:
  1. Identify the business(es) the firm is in.
  2. Take the unlevered industry beta for each.
  3. Weight them by the value (or revenue/EBIT as a proxy) of each business.
  4. Relever the result at the firm's market D/E. `scripts/dcf.py wacc` takes a `businesses` list.
- Young or high-growth firms: start with a higher beta or cost of capital, then move it toward the market (beta ≈ 1) as the firm matures.
- Financials: use the average beta of firms with a similar business model. Investment banking and trading get higher betas than retail banking.

## 6. Cost of debt and synthetic ratings

- Pre-tax cost of debt = risk-free rate + default spread for the firm's rating (+ country default spread, for firms in risky countries).
- **No rating?** Compute interest coverage = EBIT / interest expense and map it to a synthetic rating. The table is built into `scripts/dcf.py`. Use the `small_firm` flag for market caps under about $5bn, which uses stricter thresholds.
- Default spreads move with market conditions. The script's table is illustrative (circa 2024), so refresh it from Damodaran's `ratings.html` and pass `spread_table` when precision matters. July 2023 reference points from the book: BBB 1.89%, A− 1.54%.
- A money-losing firm (negative EBIT) maps to the lowest ratings. For young firms with little debt this barely matters. Use the sector-average cost of debt instead.

## 7. Tax rates

- **Effective tax rate** (taxes paid / taxable income) for the early forecast years. It is often lower than the marginal rate because of credits and deferrals.
- Move the rate linearly to the **marginal rate** by the terminal year. The US marginal rate in 2023 was about 25% (21% federal plus state and local).
- **Net operating losses (NOLs)** shelter income from tax until they are used up. Losses in the forecast also add to the NOL. Pass `nol_carryforward` to the script.
- Use the marginal rate for the interest tax shield in the cost of debt and when relevering beta.

## 8. Cost of capital: sanity ranges

Distribution of costs of capital in US$ (July 2023), from the book:

| Percentile | US | Emerging | Europe | Japan | Global |
|---|---|---|---|---|---|
| 10th (safest) | 6.01% | 8.08% | 7.26% | 7.71% | 7.39% |
| 25th | 7.26% | 9.56% | 8.64% | 9.07% | 9.08% |
| Median | 9.63% | 11.19% | 10.41% | 10.72% | 10.60% |
| 75th | 10.88% | 12.97% | 12.02% | 11.50% | 12.07% |
| 90th (riskiest) | 11.63% | 15.31% | 14.25% | 13.10% | 14.04% |

These levels shift with interest rates. Update them from Damodaran's current data when possible. Your estimate should land in a percentile that fits the story: a stable consumer staple near the bottom quartile, a money-losing young firm near the top. If it doesn't, either the input is wrong or the story needs explaining.

## 9. Revenue growth

Past growth and analyst or management forecasts are weak predictors. Use them as inputs, not answers. Two ways to forecast:
- **Top-down (preferred for young firms and story-driven valuations):** total addressable market (TAM) in year N × target market share × the firm's revenue slice (take rate). Define the market carefully, because a narrow definition shrinks it. Airbnb is "apartment rental" or "hospitality"; Zomato is "restaurant delivery" or "all food and grocery".
- **Growth path:** year-1 growth (informed by guidance and recent quarters) → high-growth rate for years 2–5 → linear fade to stable growth by year 10. The book's patterns:
  - mature, low growth (KHC): 2% falling to 1%
  - large growth (Alphabet): 8% falling to 4%
  - young (Airbnb): 40%, then 25%, falling to 2%
  - declining (Bed Bath & Beyond): −10%, then −5%, then recovering to 3%
- **Scaling:** high growth gets harder as the firm gets bigger (80% a year for 5 years is an 18× size increase). Check that implied year-10 revenue is plausible against the TAM and the largest competitors.

## 10. Operating margins

- Set a **target (steady-state) margin** from the economics of the business: unit economics, and margins of mature, larger peers (for example the industry median, or the best-in-class competitor with a similar model).
- Then set the **pathway**: how many years to reach the target. It is slower when fixed costs are high or competition is intense.
- A negative margin today is fine. A valuable business needs a believable path to profit.
- High current margins in a niche can come down as competitors arrive.
- Stock-based compensation stays in the expenses.

## 11. Reinvestment (sales-to-capital)

- Sales-to-capital = revenue generated per dollar of invested capital. Estimate it from the firm's history (Δrevenue / Δinvested capital over several years) and the industry average.
- The book's examples:

  | Firm | Sales-to-capital |
  |---|---|
  | KHC | 1.49 |
  | Airbnb | 2.0 |
  | Alphabet | 3.09 |

- Alternatives:
  - When margins are stable: reinvestment rate = g / ROIC.
  - "Investment holiday" firms that already built capacity: little reinvestment until that capacity is used up.
- **Check:** the implied ROIC (NOPAT / invested capital) each year should be plausible and should converge toward your stable ROC. Pass `invested_capital` to get the ROIC column.

## 12. Stable-growth (terminal) inputs

- **When:** don't wait too long. Most firms are in stable growth by year 5–10. Only firms with strong, durable advantages justify a full 10-year high-growth period.
- **Growth:** ≤ the risk-free rate. Use well below it for aging or declining businesses (KHC 1%), and negative for businesses in permanent decline (tobacco, fossil fuels).
- **Cost of capital:** move it toward the market median, or the industry median for mature firms (Airbnb 8.5% → 7.12%, Alphabet 11.27% → 9%).
- **ROC in perpetuity:** set it equal to the cost of capital (no excess returns, the conservative default) or a modest premium where there is a durable moat.

  | Firm | Stable ROC | Stable cost of capital |
  |---|---|---|
  | KHC (brand) | 10% | 7.5% |
  | Alphabet (network effects) | 15% | 9% |
  | Bed Bath & Beyond | 7.5% | 7.5% (= cost of capital) |
  | Toyota | 5.09% | 5.09% (= cost of capital) |

- **Check the terminal value's share of total value:** 50–75% is typical for a mature firm. More than 100% is possible for young firms with negative near-term cash flows.

## 13. Failure probability and default rates

Cumulative default probability by Moody's rating, 1920–2022:

| Rating | Within 5 years | Within 10 years |
|---|---|---|
| Aaa | 0.10% | 0.70% |
| Aa | 0.60% | 1.80% |
| A | 1.00% | 2.70% |
| Baa | 2.30% | 5.20% |
| Ba | 8.30% | 16.40% |
| B | 19.30% | 31.90% |
| Caa-C | 31.50% | 46.00% |

- **Young firms:** in US Bureau of Labor Statistics data, about 45% of businesses founded in 2006 survived 5 years and about 24% survived 15 years. A publicly traded young firm with cash and access to capital is far safer than that: the book used 10% for both Airbnb and Zomato. Distress proceeds were 50% of fair value for Airbnb.
- **Distressed firms:** use the rating-based probability, with distress proceeds as a percentage of book assets or fair value. Bed Bath & Beyond used 31.9% (B rating) and 25% of fair value.

## 14. Equity bridge items

- **Cash:** all cash and marketable securities. If the cash is trapped or likely to be wasted (governance concerns), a discount may be warranted. Say so explicitly.
- **Cross-holdings:**
  - Minority stakes in other firms are not in operating income, so add their market or estimated value.
  - For majority-owned (consolidated) subsidiaries, subtract the minority interest at estimated market value. Book value is a fallback.
- **Debt:** all interest-bearing debt (short and long term) plus lease liabilities. Do not include accounts payable or other operating liabilities.
- **Other claims:** underfunded pensions and retiree health obligations, and expected litigation losses.
- **Options:** value outstanding employee options with option pricing (`scripts/dcf.py options`, dilution-adjusted Black-Scholes). The inputs are the number outstanding, the weighted average strike and remaining life, and the stock volatility (all in the 10-K equity-compensation note). Do not use the treasury-stock method.
- **Shares:** basic shares outstanding plus RSUs (restricted shares granted). Do not add future expected issuance.

## 15. Historical anchors from the book

Approximate values to compare your own numbers against:

| Company (date) | Stage / type | Key inputs | Value/share vs. price |
|---|---|---|---|
| Kraft Heinz (Jul 2023) | Mature | g 2%→1%, margin 13.7%→15%, S/C 1.49, WACC 7.56%→7.50%, stable ROC 10% | $20.60 vs $36 |
| Alphabet (Aug 2023) | Growth | g 8%→4%, margin 30%→32%, S/C 3.09, WACC 11.27%→9%, stable ROC 15%, R&D capitalized (3-yr life) | $112.79 vs $131 |
| Airbnb (Nov 2020 IPO) | Young | bookings growth 40%/25%→2%, take rate 12.65%→14%, margin −22.6%→25%, S/C 2.0, WACC 8.5%→7.12%, p_fail 10% (proceeds 50%) | ≈$47 (op. assets $29.6bn → equity $31.7bn after options ÷ 671m shares) |
| Zomato (Jul 2021 IPO) | Young, emerging market | TAM-based, 40% share, 22% take rate, margin −10%→35%, INR WACC 10.25%→8.97%, g 4.25% INR, p_fail 10% | ₹43 vs ₹72 opening |
| Bed Bath & Beyond (2022) | Declining / distressed | revenue −10%/−5%→+3%, margin −1%→5.54%, WACC 8.79%→7.5%, p_default 31.9%, distress proceeds 25% | $3.33 vs $8.79 |
| Unilever (Aug 2023) | Mature, control value | status quo €42.44, optimal €49.05, P(change) 60% | expected ~€46.4 vs €52.26 |
| Citigroup (May 2023) | Bank | ROE 8.78%, payout 29.14%, k_e 11.67%, g 3% | DDM $55.68; FCFE $68.58 vs $46.32 |
| Toyota (early 2009) | Cyclical | normalized margin 7.33% (1998–2009 average), g 1.5%, ROC = WACC 5.09% | ¥4,735 vs ¥3,060 |
| Shell (Aug 2023) | Commodity | revenue restated at $80.78 oil, margin → 10% historical average, WACC 9.11%, g 2%, ROC 10% | $74.60 |

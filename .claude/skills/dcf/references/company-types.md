# Adapting the DCF to the company's life-cycle stage and sector

The DCF structure stays the same for every company. What changes is which inputs matter most and where the estimation traps are. Classify the company first, then read its section.

| Category | Value drivers to focus on |
|---|---|
| Young growth | Revenue growth (TAM × share), target margin, survival probability |
| Growth | How growth scales down, whether margins hold up, quality of growth (ROIC vs. cost of capital) |
| Mature | Operating slack, financial slack (debt mix), probability of management change |
| Declining / distressed | Going-concern value, probability of default, what happens in default |
| Financial services | Equity risk, quality of growth (ROE), regulatory capital |
| Cyclical / commodity | Normalized earnings, normalized commodity price, long-term growth and excess returns |
| Intangible-heavy | Capitalizing intangible investment (R&D, brand, customer acquisition), efficiency of that investment |

A company can fit more than one category, for example a cyclical firm in decline or a growth firm with heavy R&D. Apply each section that fits.

---

## Young growth companies (little history, small revenue, losses)

Typical cases: recent IPOs, pre-profit platforms, biotech with early revenue.

- **Revenue:** build it top-down as TAM × market share × take rate. Note that the market definition can change the answer by several times.
- **Margins:** take the target margin from mature peers with the same model, then lay out a path from today's losses to that target. Treat stock-based compensation as an expense.
- **Taxes:** NOLs carried forward shelter early profits.
- **Reinvestment:** use a sales-to-capital ratio from history and competitors. Early FCFF is usually negative. Do not add the future shares that will be issued to cover it; the negative FCFF already captures the dilution.
- **Discount rate:** use sector or market-wide statistics adjusted upward for youth (for example, the top-quartile cost of capital). Move it toward the market average as the firm matures.
- **Terminal value:** it can be 80–100%+ of value. Apply the same rules as for any firm: g ≤ the risk-free rate, mature cost of capital, reinvestment = g/ROC.
- **Survival:** apply `Value × (1 − p) + Distress value × p`.
- **Bridge:** add IPO proceeds to cash. Subtract the value of options, which are usually large. Use multiple share classes if they exist.
- **Key-person discount:** if the business depends on its founder, value it with and without them.
- **What to look for:** a big market, cost discipline, access to capital, a deep bench of key people, and a product that is hard to imitate.
- **Expect wide disagreement.** Show 2–3 alternative stories and their values, as the book does for Zomato (Table 5.5). This is where valuation pays most.

## Growth companies (scaling up, profitable or nearly so)

- **Clean the accounts:** capitalize R&D and other intangible investments. This lowers ROIC and raises margins.
- **Scale growth down:** growth must decline as the firm grows. How fast depends on market size, competition and management.
- **Margins:** decide whether current margins are temporarily low (early fixed costs, so they will rise) or temporarily high (an uncontested niche, so they will fall), then converge to a target.
- **Reinvestment:** use sales-to-capital, or g = reinvestment rate × ROIC for firms with an established record. Watch for an "investment holiday" where existing capacity covers near-term growth.
- **Risk:** use bottom-up betas, not the firm's short and unstable price history. The cost of capital is highest while growth is highest and drifts down as the firm matures. The debt ratio can rise.
- **Terminal value:** don't keep growth high for too long. Allow excess returns in stable growth only for a durable moat.
- **Share classes:** if the founder holds super-voting shares, the traded non-voting class may deserve a 5–10% discount.

## Mature companies (growth near the economy, stable margins)

- **Status quo value:** value the firm as it is currently run. Its history is a reasonable guide here.
- **Operating slack:** check whether margins and ROIC could improve under better management. Firms earning less than their cost of capital may be worth *more* if they reinvest *less*.
- **Financial slack:** find the debt ratio that minimizes the cost of capital. The usual gain is modest.
- **Non-operating assets:** large idle cash may deserve a discount if management is likely to waste it. Hidden value can sit in cross-holdings.
- **Acquisition-driven growth** is harder to value and often worth less than organic growth.
- **Value of control:** compute status quo and optimal values, then `Expected value = SQ + P(change) × (Optimal − SQ)`. Management change is more likely with poor performance, a small independent board, high institutional ownership, a competitive industry, or an activist investor present.
- **What to look for:** passive value (solid firms that are out of favor) or activist value (badly run firms with a credible catalyst for change).

## Declining and distressed companies

- First decide whether the decline is reversible (fixable by new management) or permanent (the whole industry is shrinking).
- **Going-concern DCF:** let revenue shrink, assume margins recover only to a realistic level (for example the industry average), allow negative reinvestment (capital released from closing stores), and lower the cost of capital as debt falls.
  - Stable growth can be **negative** for industries in permanent decline.
  - Stable ROC equals the cost of capital.
- **Distress:** p_distress comes from the rating's cumulative default table (`inputs-guide.md`, section 13). Distress proceeds are a percentage of book assets or fair value. If proceeds plus cash are less than debt, equity gets 0 in that scenario.
- **Equity as a call option:** with heavy debt and a volatile business, equity can be worth more than its DCF value, even when firm value is below the face value of debt. Mention this when the DCF value of equity is near zero.
- **Relative check:** compare with other distressed peers, or with healthy peers' multiples applied to recovered (future) revenue, discounted back and adjusted for distress.

## Financial service firms (banks, insurers, investment banks, asset managers)

You can't separate debt from operations (deposits are the bank's raw material), and capex and working capital are undefined. So **value equity directly**, using the cost of equity. Use the `ddm` command in the script, or work by hand.

- **Cost of equity:** use the sector beta for a similar business model. A better option is the **implied cost of equity** from peer pricing, `k_e = g + (ROE − g)/(P/BV)`. Use the 25th or 75th percentile for safer or riskier banks.
- **Growth must tie to ROE:** g = ROE × (1 − payout). The key input is the long-run ROE, not the near-term EPS growth.
- **Payout:** include buybacks, averaged over several years. Stable payout = 1 − g/ROE.
- **FCFE alternative:** FCFE = net income − the increase in regulatory capital needed to reach the target Tier 1 ratio. Banks short of their capital target are worth less.
- **Excess return view:** equity = book equity + PV of (ROE − k_e) × book equity. A bank earning ROE below k_e forever should trade below book.
- **Multiples:** use P/BV against ROE (the companion variable) and PE. Never use EV multiples. Watch for provisioning differences, and for mixes of businesses within one firm.
- **What to look for:** capital above regulatory requirements, average or below-average risk, transparent reporting, and barriers to entry that protect ROE.

## Cyclical and commodity companies

- **Don't value a cyclical at the peak or the trough.** Normalize first:
  1. Average margin over a full cycle (5–10 years) × current revenue. This is preferred over averaging absolute profits, which understates a growing firm.
  2. Sector-average margin when the firm's own history is short or unreliable.
- **Commodity firms:** restate revenue at a normalized commodity price. Use the inflation-adjusted historical average, a supply-and-demand estimate, or **futures/forward prices**. Futures prices keep your commodity view out of the company valuation and allow hedging.
  - A regression of past revenue on the commodity price is a practical way to restate revenue (the book does this for Shell).
  - Present value per share as a function of the commodity price (a sensitivity table).
- **Finite resources:** perpetual growth may not be appropriate. Consider a reserve-life-limited forecast.
- **Undeveloped reserves are real options.** DCF tends to undervalue firms with large undeveloped reserves, especially when price volatility is high. Mention this qualitatively.
- **Distress risk** can come from macro conditions rather than management. Check the balance sheet against a downturn scenario.
- **Multiples:** cyclicals look cheapest on PE at the peak of the cycle. Use multiples of normalized earnings. Comparing current multiples is fine when the whole sector moves together.

## Intangible-heavy companies (tech, pharma, consumer brands, consulting, subscription)

- Accountants expense investments that create long-lived intangible assets:
  - R&D (tech, pharma)
  - brand advertising (consumer brands)
  - recruiting and training (consulting)
  - customer acquisition (subscription and user-based firms)
- Capitalize them: choose an amortizable life, build the asset, and adjust EBIT, invested capital and reinvestment (`scripts/dcf.py rnd`). Choose the life from how long the spending pays off: about 10 years for pharma, about 3 for software and internet.
- After the adjustment, margins usually rise and ROIC usually falls. Margins rise because growing R&D spending exceeds the amortization of past spending. ROIC falls because the research asset enlarges invested capital.

---
name: dcf
description: Estimate the intrinsic value per share of any publicly traded stock with a discounted cash flow (DCF) valuation, following Aswath Damodaran's method in "The Little Book of Valuation". The method turns a business story into revenue growth, margins, reinvestment and risk, then works through FCFF, a terminal value, the equity bridge, and value per share against the market price. Use this skill whenever the user asks what a stock or company is worth, its fair value, intrinsic value or price target, or whether it is undervalued or overvalued. Also use it for a DCF, FCFF/FCFE or dividend discount model; for WACC, cost of capital, beta or terminal value questions; and for "what is the market pricing in" questions. It applies to companies at any stage (young, growth, mature, declining, banks, cyclicals, commodity producers), even when the user doesn't say "DCF".
---

# DCF valuation (Damodaran method)

The goal is an intrinsic value per share that the user can trust because they can trace it: every number has a source and a reason in the company's story, the arithmetic is reproducible, and the uncertainty is shown openly rather than hidden.

Some principles from the book shape every step:

- **Value comes from cash flows, growth and risk.** Qualities like a great brand or great management count only through those three. Don't add premiums on top of a finished valuation.
- **Every number needs a story, and every story needs a number.** A spreadsheet without a narrative is just a financial model. A narrative without numbers is a fairytale.
- **Keep the model as simple as possible.** Fewer inputs, each well justified, beat many inputs each guessed.
- **All valuations are biased and all are wrong.** State the biases, show sensitivities, and aim to be less wrong than the market rather than precise.
- **Growth is not free.** It requires reinvestment, and it adds value only when returns on capital exceed the cost of capital.
- **Nothing is forever.** Growth fades, excess returns shrink, and some firms fail.

## Files in this skill

- `scripts/dcf.py` is a standard-library Python calculator. It is the source of truth for the arithmetic; don't redo the math by hand. Its subcommands:
  - `value`: FCFF model, equity bridge and sensitivity tables
  - `wacc`: cost of capital, including bottom-up beta and synthetic rating
  - `rnd`: R&D capitalization
  - `options`: employee option value
  - `ddm`: dividend discount model for banks and insurers
- `assets/example_inputs.json` is a complete input file (the book's Kraft Heinz case). Copy it and edit it.
- `references/inputs-guide.md` covers how to estimate every input, where to find the data, sanity ranges, and benchmarks from the book. **Read it before choosing inputs.**
- `references/company-types.md` covers adjustments for young, growth, mature, declining, financial, cyclical/commodity and intangible-heavy firms. **Read the section(s) for the company's type.**
- `references/formulas.md` lists every formula, for explaining results or for cases the script doesn't cover.

## Workflow

### 1. Frame the job

Confirm the ticker or company, the currency for the valuation, and the valuation date (today unless the user says otherwise).

Ask only about things you can't find yourself. If the user supplied numbers or a filing, use them. Otherwise gather the data (step 2). Check whether the user owns the stock or already has a view on it; that is a bias worth noting.

### 2. Gather the data

Use filings (10-K, 10-Q, annual report) for the company's numbers, Damodaran's data pages for industry betas, margins, sales-to-capital, ERP and default spreads, and current market data for the price, shares and risk-free rate. `references/inputs-guide.md` §1 lists the sources.

Record each input with its value, source and date; this becomes the input table in the report. Don't fabricate missing figures. If something can't be found, make a clearly labelled assumption and say so.

Typical inputs:
- TTM revenue, EBIT and effective tax rate
- Cash, debt and leases, minority interests, cross-holdings
- Shares, RSUs and options (count, average strike, average life)
- NOLs and R&D history, when relevant
- Price, risk-free rate, ERP (revenue-weighted by region), industry unlevered beta, rating or interest coverage
- Industry margins and sales-to-capital

### 3. Classify the company and clean the base year

Decide where the company is in the life cycle (young, growth, mature or declining) and whether it is a special case (financial, cyclical/commodity or intangible-heavy). Read the matching section of `references/company-types.md`.

This choice decides:
- the model: FCFF for most firms; dividends or FCFE for banks and insurers
- which value drivers deserve the most care
- the clean-up needed: capitalize R&D, treat leases as debt, normalize cyclical earnings, restate revenue at a normalized commodity price

### 4. Write the story, then test it

In a short paragraph, describe the business the company is actually in, the size and growth of its market, its competitive advantages, how it makes money at maturity, and its main risks.

Then apply the **3P test**:
- *Possible*: is there any pathway to this outcome?
- *Plausible*: has it worked at a smaller scale?
- *Probable*: can it scale, and do the barriers to entry hold?

Bigger stories need stronger evidence. For young or contested companies, sketch one or two alternative stories as well; you'll value them in step 8.

### 5. Turn the story into inputs

Map each part of the story to an input:

| Story element | Input |
|---|---|
| Market size, scaling | Revenue growth: year 1, years 2–5, fade to stable by year 10 (or TAM × share × take rate) |
| Unit economics, competition | Target operating margin and the year it's reached |
| Capital intensity | Sales-to-capital ratio (reinvestment) |
| Operating risk | Cost of capital: start value, drifting toward the mature level after the high-growth years |
| Survival risk | Probability of failure and the proceeds if it fails |
| Durability of advantages | Stable-period ROC (equal to the cost of capital if there's no moat) |
| Long-run economy | Stable growth rate, no higher than the risk-free rate |

Compute the cost of capital with `python3 scripts/dcf.py wacc <file.json>`. Bottom-up unlevered beta goes in `businesses` or `unlevered_beta`. Give a `rating` with `default_spread`, or give `ebit` with `interest_expense` to get a synthetic rating.

Check the result against the percentile table in `references/inputs-guide.md` §8.

For R&D-heavy firms, run `rnd` first and use the adjusted EBIT, invested capital and margin.

### 6. Run the valuation

Copy `assets/example_inputs.json` into the working directory, for example `<ticker>_dcf_inputs.json`, fill in the inputs, and run:

```bash
python3 <skill-dir>/scripts/dcf.py value <ticker>_dcf_inputs.json   # markdown report
python3 <skill-dir>/scripts/dcf.py value <ticker>_dcf_inputs.json --json  # machine-readable
```

Key input fields:
- `revenue_growth`, `revenue_growth_year1`, `stable_growth`
- `margin_year1`, `target_margin`, `margin_convergence_year`
- `effective_tax_rate`, `marginal_tax_rate`
- `sales_to_capital`, `reinvestment_lag` (1 = each year's reinvestment funds next year's revenue growth, as in the book's KHC and Alphabet cases; 0 = it funds the same year's growth, as in the Airbnb case)
- `cost_of_capital`, `stable_cost_of_capital`, `stable_roc`
- `nol_carryforward`, `failure`, `bridge`

Any per-year path can also be given as an explicit 10-element list.

Employee options: get their value from `python3 scripts/dcf.py options <file.json>`, using your preliminary value per share, then put it in `bridge.options_value` and rerun. Don't use the treasury-stock method for options.

Banks and insurers: use `python3 scripts/dcf.py ddm <file.json>` with `net_income`, `roe`, `payout_ratio`, `cost_of_equity`, `stable_growth`, `stable_roe` and `shares_outstanding`. For the FCFE (regulatory capital) or excess-return variants, see `references/formulas.md` §10.

### 7. Check the output before believing it

Fix the inputs and rerun if any of these look wrong:
- **Terminal value:** stable growth is no higher than the risk-free rate. Terminal reinvestment equals g/ROC. Terminal value as a share of operating value is reasonable for the stage: about 50–75% for mature firms, and it can exceed 100% for young firms.
- **ROIC:** the implied ROIC path (pass `base.invested_capital`) is plausible and converges toward the stable ROC.
- **Scale:** year-10 revenue is plausible against the market size and the largest competitors.
- **Cost of capital:** it moves toward the mature level in stable growth. Beta moves toward 1 or the industry average.
- **Bridge:** cash and non-operating assets are added. Debt including leases, minority interests and option value are subtracted. The share count includes RSUs and excludes future issuance.
- **Consistency:** cash flows, discount rate and growth are all in the same currency, and either all nominal or all real.
- Read and address the script's warnings.

### 8. Sensitivity, alternative stories, and what the price implies

The `value` command prints two grids: revenue growth × target margin, and WACC × stable growth.

From the grids, work out what the market price implies: the combination of growth and margin the company must deliver to justify it. Say whether that combination passes the 3P test.

For young or contested companies, value two or three alternative stories (pessimistic, base, optimistic) and report each one's value.

### 9. Cross-check with pricing (optional but useful)

Compare one or two multiples with peers, choosing multiples that fit the company type:
- EV/Sales or EV/EBITDA for most firms
- P/BV with ROE for banks
- multiples of normalized earnings for cyclicals

Use medians, not means. Control for the companion variable (`references/formulas.md` §12). If the intrinsic value and the pricing disagree, explain why. For example, the whole sector may be mispriced, or the market may be pricing a different story. That disagreement is information, not an error.

## Report format

Unless the user asks for something else, write the report as markdown with these sections. Keep the prose tight; tables carry the numbers.

```markdown
# <Company> (<Ticker>): DCF valuation as of <date>

## Bottom line
Value per share X vs. price Y → under/over-valued by Z%. One or two sentences on the story that produces this value, and the one or two assumptions it is most sensitive to.

## The story
Business, market, competitive position, path to maturity, key risks. Include the 3P verdict.

## Inputs
| Input | Value | Source / reasoning |
(revenue base, growth path, margin path, tax, sales-to-capital, cost of capital build-up, stable-state assumptions, failure probability, bridge items)

## Valuation
The forecast table, terminal value and equity bridge from `dcf.py`.

## Sensitivity & what the price implies
The grids, and the growth/margin combination the current price requires.

## Cross-check (pricing)
Optional, brief.

## Risks, biases and what would change the story
Story breaks, changes and shifts to watch for (for example a competitor cutting prices, regulation, or the macro cycle).

*This is an educational estimate based on public information and stated assumptions, not investment advice.*
```

Also save the filled input JSON next to the report, so the user can change an assumption and rerun the script.

## Common mistakes to avoid

- **Stable growth above the risk-free rate**, or a long high-growth period with no reinvestment to pay for it.
- **Mismatched cash flows and discount rates:** FCFF must be discounted at the cost of capital, and FCFE or dividends at the cost of equity. Currencies and inflation must match too.
- **Regression beta for a young firm or a firm that has changed businesses.** Use a bottom-up beta.
- **Book-value weights in the WACC.** Use market values, with book debt as the proxy for market debt.
- **Ignoring leases, minority interests, cross-holdings or options in the bridge.** Ignoring SBC as an expense.
- **Counting failure risk twice**, by raising the discount rate and also applying a failure probability. Use the probability.
- **Valuing a cyclical firm on peak or trough earnings.** Valuing a bank with FCFF or EV multiples.
- **Recomputing with `(1+r_t)^t` when the discount rate changes over time.** The script uses cumulative factors.
- **False precision.** Report the value with a sensible number of significant figures, alongside the sensitivity range.

# dcf-lab

Intrinsic valuations of listed companies, using the method in Aswath Damodaran's *The Little Book of Valuation*.

## Layout

- `.claude/skills/dcf/` is the `dcf` Claude Code skill (project-level). When Claude Code runs in this repo, it uses the skill automatically for questions like "value X" or "is X undervalued?".
  - `SKILL.md` describes the workflow: story → inputs → FCFF → terminal value → equity bridge → sensitivity → report.
  - `scripts/dcf.py` is the calculator (standard-library Python). Subcommands: `value`, `wacc`, `ddm`, `rnd`, `options`.
  - `references/` covers how to estimate inputs, adjustments by company type, and formulas.
  - `assets/example_inputs.json` is the book's Kraft Heinz example.
- `valuations/<company>/` holds one folder per valuation, each with its input JSONs, the script output and the written report.

## Rerunning a valuation

```bash
python3 .claude/skills/dcf/scripts/dcf.py wacc  valuations/tilaknagar/TI_wacc_inputs.json
python3 .claude/skills/dcf/scripts/dcf.py value valuations/tilaknagar/TI_dcf_inputs.json
```

Edit any assumption in the JSON and rerun.

## How it was made

The skill was built with [Claude Code](https://claude.com/claude-code) from a single source, Aswath Damodaran's *The Little Book of Valuation* (Updated Edition, 2024).

1. **Read the book.** Claude extracted the full text of the PDF and read it cover to cover: intrinsic and relative valuation, story-to-numbers, and the chapters on young, growth, mature, declining, financial, and cyclical/commodity companies. The book itself is not included in this repo.
2. **Rebuild the formulas.** The PDF prints its equations as images, so they didn't survive text extraction. Claude rewrote them in plain text in `references/formulas.md`. They cover FCFF and FCFE, CAPM with bottom-up levered beta, synthetic ratings, terminal value with the g/ROC reinvestment link, cumulative discounting, the equity bridge, the failure adjustment, the DDM, and R&D capitalization.
3. **Distill the method into a skill.** Following Anthropic's skill-creator guidelines:
   - `SKILL.md` holds the workflow (story → 3P test → inputs → model → checks → sensitivity → report).
   - The `references/` files hold the detail and are loaded only when needed.
4. **Write a deterministic calculator.** `scripts/dcf.py` (standard-library Python) does the arithmetic, so results are reproducible rather than computed by hand.
5. **Check the calculator against the book's worked examples:**

   | Book example | Calculator | Book |
   |---|---|---|
   | Kraft Heinz, terminal value | $49,316m | $49,316m |
   | Kraft Heinz, operating assets | $44,477m | $44,538m |
   | Kraft Heinz, cost of equity | 8.99% | 9.00% |
   | Kraft Heinz, WACC | 7.56% | 7.56% |
   | Kraft Heinz, synthetic rating | A− | A− |
   | Alphabet, R&D asset | $79,450m | $79,450m |
   | Alphabet, R&D amortization | $32,878m | $32,878m |
   | Citigroup, DDM value per share | $55.70 | $55.68 |
   | Airbnb, terminal value | $63,860m | $63,860m |
   | Airbnb, year-5 tax rate (losses carried forward) | 14.05% | 14.05% |

6. **Try it on a real stock.** The first live run was Tilaknagar Industries (`valuations/tilaknagar/`, Dec 2026). Data came from company results, Screener, CRISIL, and Damodaran's January 2026 datasets.

### Known gaps (from the first run)

- The growth × margin sensitivity grid ignores a separate year-1 growth input, so its centre cell can differ slightly from the base value.
- There's no built-in guidance for companies with a recent acquisition (run-rate base year, acquisition amortization, tax-deductible acquired intangibles).
- There's no bridge field for outstanding warrants, and no direct input for an observed cost of debt.
- Alternative stories (bear, base, bull) are scripted by hand rather than supported by the calculator.

Valuations here are educational estimates, not investment advice.

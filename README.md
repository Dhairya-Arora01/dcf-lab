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

Valuations here are educational estimates, not investment advice.

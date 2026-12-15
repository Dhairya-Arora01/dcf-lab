#!/usr/bin/env python3
"""
Damodaran-style DCF calculator (standard library only).

Subcommands
  value    FCFF valuation of a non-financial company from a JSON input file
  ddm      Dividend discount model for banks / insurers (equity valuation)
  wacc     Cost of equity, cost of debt (actual or synthetic rating) and cost of capital
  rnd      Capitalize R&D (or any intangible investment) to adjust EBIT and invested capital
  options  Value employee options (Black-Scholes, dilution-adjusted) to subtract from equity

Every subcommand reads a JSON file and prints a markdown report (or JSON with --json).
See assets/example_inputs.json and references/formulas.md for the meaning of each field.
"""

import argparse
import json
import math
import sys

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def pct(x, d=2):
    return "n/a" if x is None else f"{x * 100:.{d}f}%"


def num(x, d=0):
    if x is None:
        return "n/a"
    return f"{x:,.{d}f}"


def linear(start, end, steps):
    """Return `steps` values moving linearly from start (exclusive) to end (inclusive)."""
    return [start + (end - start) * (i + 1) / steps for i in range(steps)]


def as_list(value, n, name):
    if isinstance(value, list):
        if len(value) != n:
            sys.exit(f"error: '{name}' list must have {n} entries (got {len(value)})")
        return [float(v) for v in value]
    return [float(value)] * n


# ---------------------------------------------------------------------------
# FCFF valuation
# ---------------------------------------------------------------------------


def build_paths(cfg):
    f = cfg["forecast"]
    n = int(f.get("years", 10))
    hg = int(f.get("high_growth_years", 5))
    g_stable = float(f["stable_growth"])

    # revenue growth -------------------------------------------------------
    if isinstance(f.get("revenue_growth"), list):
        growth = as_list(f["revenue_growth"], n, "revenue_growth")
    else:
        g1 = float(f.get("revenue_growth_year1", f["revenue_growth"]))
        g_hg = float(f["revenue_growth"])
        growth = [g1] + [g_hg] * (hg - 1) + linear(g_hg, g_stable, n - hg)

    # operating margin ------------------------------------------------------
    if isinstance(f.get("operating_margin"), list):
        margin = as_list(f["operating_margin"], n, "operating_margin")
    else:
        m1 = float(f.get("margin_year1", cfg["base"]["operating_income"] / cfg["base"]["revenue"]))
        target = float(f["target_margin"])
        conv = int(f.get("margin_convergence_year", hg))
        margin = []
        for t in range(1, n + 1):
            if t >= conv or conv == 1:
                margin.append(target)
            else:
                margin.append(target - (target - m1) * (conv - t) / (conv - 1))

    # tax rate --------------------------------------------------------------
    t_eff = float(f.get("effective_tax_rate", cfg["base"].get("effective_tax_rate", f["marginal_tax_rate"])))
    t_mar = float(f["marginal_tax_rate"])
    if isinstance(f.get("tax_rate"), list):
        tax = as_list(f["tax_rate"], n, "tax_rate")
    else:
        tax = [t_eff] * hg + linear(t_eff, t_mar, n - hg)

    # sales to capital -------------------------------------------------------
    s2c = as_list(f["sales_to_capital"], n, "sales_to_capital")

    # cost of capital --------------------------------------------------------
    if isinstance(f.get("cost_of_capital"), list):
        wacc = as_list(f["cost_of_capital"], n, "cost_of_capital")
    else:
        w0 = float(f["cost_of_capital"])
        ws = float(f.get("stable_cost_of_capital", w0))
        wacc = [w0] * hg + linear(w0, ws, n - hg)

    return n, growth, margin, tax, s2c, wacc


def value_fcff(cfg):
    base = cfg["base"]
    f = cfg["forecast"]
    n, growth, margin, tax, s2c, wacc = build_paths(cfg)
    g_stable = float(f["stable_growth"])
    t_mar = float(f["marginal_tax_rate"])
    wacc_stable = float(f.get("stable_cost_of_capital", wacc[-1]))
    roc_stable = float(f.get("stable_roc", wacc_stable))
    lag = int(f.get("reinvestment_lag", 1))
    nol = float(f.get("nol_carryforward", 0.0))
    warnings = []

    # revenues, including terminal year (n+1) for lagged reinvestment
    rev = [float(base["revenue"])]
    for g in growth:
        rev.append(rev[-1] * (1 + g))
    rev_terminal = rev[-1] * (1 + g_stable)
    rev_ext = rev + [rev_terminal]  # index 0 = base, n+1 = terminal

    rows = []
    ic = base.get("invested_capital")
    ic = float(ic) if ic is not None else None
    cum = 1.0
    pv_sum = 0.0
    for t in range(1, n + 1):
        ebit = rev[t] * margin[t - 1]
        # taxes with NOL carryforward
        if ebit <= 0:
            nol += -ebit
            taxes = 0.0
        else:
            sheltered = min(nol, ebit)
            nol -= sheltered
            taxes = (ebit - sheltered) * tax[t - 1]
        nopat = ebit - taxes
        idx_hi = min(t + lag, n + 1)
        reinv = (rev_ext[idx_hi] - rev_ext[idx_hi - 1]) / s2c[t - 1]
        fcff = nopat - reinv
        cum *= 1 + wacc[t - 1]
        pv = fcff / cum
        pv_sum += pv
        roic = None
        if ic is not None:
            roic = nopat / ic if ic > 0 else None
            ic += reinv
        rows.append(dict(year=t, growth=growth[t - 1], revenue=rev[t], margin=margin[t - 1], ebit=ebit,
                         tax_rate=(taxes / ebit if ebit > 0 else 0.0), nopat=nopat, reinvestment=reinv,
                         fcff=fcff, wacc=wacc[t - 1], cum_factor=cum, pv=pv, roic=roic))

    # terminal value
    if g_stable >= wacc_stable:
        sys.exit("error: stable growth must be below the stable cost of capital")
    rf = cfg.get("risk_free_rate")
    if rf is not None and g_stable > float(rf) + 1e-9:
        warnings.append(f"Stable growth {pct(g_stable)} exceeds the risk-free rate {pct(float(rf))}; "
                        "the book caps perpetual growth at the risk-free rate.")
    if roc_stable <= 0:
        sys.exit("error: stable_roc must be positive")
    term_ebit = rev_terminal * float(f["target_margin"] if "target_margin" in f else margin[-1])
    term_nopat = term_ebit * (1 - t_mar)
    term_reinv_rate = g_stable / roc_stable
    term_fcff = term_nopat * (1 - term_reinv_rate)
    tv = term_fcff / (wacc_stable - g_stable)
    pv_tv = tv / cum
    op_value = pv_sum + pv_tv
    if term_reinv_rate > 1:
        warnings.append("Terminal reinvestment rate exceeds 100% (stable growth too high vs. stable ROC).")
    if g_stable < 0 and term_reinv_rate < 0:
        warnings.append("Negative stable growth: terminal reinvestment is negative (capital released).")

    # failure adjustment
    fail = cfg.get("failure", {}) or {}
    p_fail = float(fail.get("probability", 0.0))
    if "proceeds" in fail:
        proceeds = float(fail["proceeds"])
    else:
        proceeds = op_value * float(fail.get("proceeds_pct_of_value", 0.5))
    op_value_adj = (1 - p_fail) * op_value + p_fail * proceeds

    # equity bridge
    b = cfg["bridge"]
    cash = float(b.get("cash", 0))
    nonop = float(b.get("non_operating_assets", 0)) + float(b.get("cross_holdings", 0))
    debt = float(b.get("debt", 0))
    minority = float(b.get("minority_interest", 0))
    other_claims = float(b.get("other_claims", 0))
    options = float(b.get("options_value", 0))
    equity = op_value_adj + cash + nonop - debt - minority - other_claims
    equity_common = equity - options
    shares = float(b["shares_outstanding"])
    vps = equity_common / shares

    tv_share = pv_tv / op_value if op_value else None
    if tv_share is not None and tv_share > 0.85 and p_fail == 0:
        warnings.append(f"Terminal value is {pct(tv_share, 0)} of operating value; check stable-growth assumptions.")
    last_roic = rows[-1]["roic"]
    if last_roic is not None and (last_roic > 0.6 or last_roic < -0.2):
        warnings.append(f"Implied year-{n} ROIC of {pct(last_roic, 1)} looks extreme; revisit sales-to-capital.")

    return dict(rows=rows, rev_terminal=rev_terminal, term_nopat=term_nopat, term_reinv_rate=term_reinv_rate,
                term_fcff=term_fcff, tv=tv, pv_tv=pv_tv, pv_fcff=pv_sum, op_value=op_value,
                p_fail=p_fail, proceeds=proceeds, op_value_adj=op_value_adj, cash=cash, nonop=nonop,
                debt=debt, minority=minority, other_claims=other_claims, options=options,
                equity=equity, equity_common=equity_common, shares=shares, value_per_share=vps,
                tv_share=tv_share, warnings=warnings, g_stable=g_stable, wacc_stable=wacc_stable,
                roc_stable=roc_stable)


def sensitivity(cfg):
    out = {}
    s = cfg.get("sensitivity", {}) or {}
    f = cfg["forecast"]
    if isinstance(f.get("revenue_growth"), list) or isinstance(f.get("operating_margin"), list):
        return out
    growths = s.get("revenue_growth", None)
    margins = s.get("target_margin", None)
    if growths is None:
        g = float(f["revenue_growth"])
        growths = [round(g + d, 4) for d in (-0.04, -0.02, 0, 0.02, 0.04)]
    if margins is None:
        m = float(f["target_margin"])
        margins = [round(m + d, 4) for d in (-0.04, -0.02, 0, 0.02, 0.04)]
    grid = []
    for g in growths:
        row = []
        for m in margins:
            c = json.loads(json.dumps(cfg))
            c["forecast"]["revenue_growth"] = g
            c["forecast"].pop("revenue_growth_year1", None)
            c["forecast"]["target_margin"] = m
            row.append(value_fcff(c)["value_per_share"])
        grid.append(row)
    out["growth_margin"] = dict(rows=growths, cols=margins, grid=grid)

    waccs = s.get("cost_of_capital", None)
    stables = s.get("stable_growth", None)
    if not isinstance(f.get("cost_of_capital"), list):
        w = float(f["cost_of_capital"])
        if waccs is None:
            waccs = [round(w + d, 4) for d in (-0.01, -0.005, 0, 0.005, 0.01)]
        if stables is None:
            gs = float(f["stable_growth"])
            stables = [round(gs + d, 4) for d in (-0.01, -0.005, 0, 0.005, 0.01)]
        grid = []
        for w_ in waccs:
            row = []
            for gs_ in stables:
                c = json.loads(json.dumps(cfg))
                shift = w_ - w
                c["forecast"]["cost_of_capital"] = w_
                if "stable_cost_of_capital" in c["forecast"]:
                    c["forecast"]["stable_cost_of_capital"] = float(c["forecast"]["stable_cost_of_capital"]) + shift
                c["forecast"]["stable_growth"] = gs_
                c.pop("risk_free_rate", None)
                try:
                    row.append(value_fcff(c)["value_per_share"])
                except SystemExit:
                    row.append(None)
            grid.append(row)
        out["wacc_growth"] = dict(rows=waccs, cols=stables, grid=grid)
    return out


def report_fcff(cfg, r, sens):
    cur = cfg.get("currency", "")
    units = cfg.get("units", "millions")
    L = []
    L.append(f"# DCF valuation: {cfg.get('company', '')} ({cfg.get('ticker', '')})")
    L.append(f"Valuation date: {cfg.get('valuation_date', 'n/a')} | Currency: {cur} | Units: {units} (per-share in {cur})\n")
    L.append("## Forecast (FCFF)\n")
    L.append("| Year | Rev growth | Revenue | Op margin | EBIT | Tax rate | NOPAT | Reinvestment | FCFF | WACC | Cum. factor | PV | ROIC |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for x in r["rows"]:
        L.append(f"| {x['year']} | {pct(x['growth'])} | {num(x['revenue'])} | {pct(x['margin'])} | {num(x['ebit'])} | "
                 f"{pct(x['tax_rate'])} | {num(x['nopat'])} | {num(x['reinvestment'])} | {num(x['fcff'])} | "
                 f"{pct(x['wacc'])} | {x['cum_factor']:.4f} | {num(x['pv'])} | {pct(x['roic'], 1)} |")
    L.append(f"| Terminal | {pct(r['g_stable'])} | {num(r['rev_terminal'])} | | | | {num(r['term_nopat'])} | "
             f"{pct(r['term_reinv_rate'])} of NOPAT | {num(r['term_fcff'])} | {pct(r['wacc_stable'])} | | | {pct(r['roc_stable'], 1)} |")
    L.append("")
    L.append("## Value bridge\n")
    L.append("| Item | Value |")
    L.append("|---|---|")
    L.append(f"| Terminal value (end of year {len(r['rows'])}) | {num(r['tv'])} |")
    L.append(f"| PV of terminal value | {num(r['pv_tv'])} |")
    L.append(f"| PV of FCFF, years 1-{len(r['rows'])} | {num(r['pv_fcff'])} |")
    L.append(f"| **Value of operating assets** | **{num(r['op_value'])}** |")
    if r["p_fail"]:
        L.append(f"| Probability of failure | {pct(r['p_fail'])} |")
        L.append(f"| Proceeds if failure | {num(r['proceeds'])} |")
        L.append(f"| Operating assets, failure-adjusted | {num(r['op_value_adj'])} |")
    L.append(f"| + Cash & marketable securities | {num(r['cash'])} |")
    L.append(f"| + Non-operating assets / cross-holdings | {num(r['nonop'])} |")
    L.append(f"| - Debt (incl. leases) | {num(r['debt'])} |")
    L.append(f"| - Minority interests | {num(r['minority'])} |")
    if r["other_claims"]:
        L.append(f"| - Other claims (pensions, litigation...) | {num(r['other_claims'])} |")
    L.append(f"| = Value of equity | {num(r['equity'])} |")
    L.append(f"| - Value of employee options | {num(r['options'])} |")
    L.append(f"| = Value of common equity | {num(r['equity_common'])} |")
    L.append(f"| / Shares outstanding (incl. RSUs) | {num(r['shares'], 2)} |")
    L.append(f"| **Value per share** | **{num(r['value_per_share'], 2)}** |")
    price = cfg.get("market_price")
    if price:
        L.append(f"| Market price | {num(float(price), 2)} |")
        L.append(f"| Price / value | {float(price) / r['value_per_share']:.2f}x |" if r["value_per_share"] > 0 else "| Price / value | n/a |")
    L.append("")
    L.append(f"Terminal value share of operating value: {pct(r['tv_share'], 1)}\n")
    if "growth_margin" in sens:
        s = sens["growth_margin"]
        L.append("## Sensitivity: value per share, revenue growth (high-growth years) x target margin\n")
        L.append("| Growth \\ Margin | " + " | ".join(pct(c, 1) for c in s["cols"]) + " |")
        L.append("|---|" + "---|" * len(s["cols"]))
        for g, row in zip(s["rows"], s["grid"]):
            L.append(f"| {pct(g, 1)} | " + " | ".join(num(v, 2) for v in row) + " |")
        L.append("")
    if "wacc_growth" in sens:
        s = sens["wacc_growth"]
        L.append("## Sensitivity: value per share, initial cost of capital x stable growth\n")
        L.append("| WACC \\ g | " + " | ".join(pct(c, 1) for c in s["cols"]) + " |")
        L.append("|---|" + "---|" * len(s["cols"]))
        for w, row in zip(s["rows"], s["grid"]):
            L.append(f"| {pct(w, 2)} | " + " | ".join(num(v, 2) if v is not None else "n/a" for v in row) + " |")
        L.append("")
    if r["warnings"]:
        L.append("## Model warnings\n")
        for w in r["warnings"]:
            L.append(f"- {w}")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# DDM for financial service firms
# ---------------------------------------------------------------------------


def value_ddm(cfg):
    """Two-stage DDM tying growth to ROE and payout (Damodaran ch. 10)."""
    n = int(cfg.get("years", 5))
    ni = float(cfg["net_income"])
    roe = as_list(cfg["roe"], n, "roe")
    payout = as_list(cfg["payout_ratio"], n, "payout_ratio")
    ke = as_list(cfg["cost_of_equity"], n, "cost_of_equity")
    g_st = float(cfg["stable_growth"])
    roe_st = float(cfg.get("stable_roe", ke[-1]))
    ke_st = float(cfg.get("stable_cost_of_equity", ke[-1]))
    rows, cum, pv_sum = [], 1.0, 0.0
    for t in range(n):
        g = roe[t] * (1 - payout[t])
        ni *= 1 + g
        div = ni * payout[t]
        cum *= 1 + ke[t]
        pv = div / cum
        pv_sum += pv
        rows.append(dict(year=t + 1, growth=g, net_income=ni, payout=payout[t], dividends=div, ke=ke[t], pv=pv))
    payout_st = 1 - g_st / roe_st
    tv = ni * (1 + g_st) * payout_st / (ke_st - g_st)
    pv_tv = tv / cum
    equity = pv_sum + pv_tv
    shares = float(cfg["shares_outstanding"])
    return dict(rows=rows, payout_stable=payout_st, tv=tv, pv_tv=pv_tv, pv_div=pv_sum, equity=equity,
                shares=shares, value_per_share=equity / shares)


def report_ddm(cfg, r):
    L = [f"# Dividend discount valuation: {cfg.get('company', '')} ({cfg.get('ticker', '')})\n",
         "| Year | Growth (ROE x retention) | Net income | Payout | Dividends | Cost of equity | PV |",
         "|---|---|---|---|---|---|---|"]
    for x in r["rows"]:
        L.append(f"| {x['year']} | {pct(x['growth'])} | {num(x['net_income'])} | {pct(x['payout'])} | "
                 f"{num(x['dividends'])} | {pct(x['ke'])} | {num(x['pv'])} |")
    L += ["", f"Stable payout = 1 - g/ROE = {pct(r['payout_stable'])}",
          f"Terminal value: {num(r['tv'])} (PV {num(r['pv_tv'])})",
          f"PV of dividends: {num(r['pv_div'])}",
          f"**Value of equity: {num(r['equity'])} -> per share {num(r['value_per_share'], 2)}**"]
    if cfg.get("market_price"):
        L.append(f"Market price: {num(float(cfg['market_price']), 2)}")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Cost of capital
# ---------------------------------------------------------------------------

# Interest coverage -> synthetic rating for large non-financial firms (Damodaran's table).
# Default spreads drift over time: refresh from Damodaran's "ratings" page and pass
# "spread_table" in the input JSON to override. Values below are illustrative (circa 2024).
SYNTHETIC_RATINGS = [
    (8.50, "AAA", 0.0059), (6.50, "AA", 0.0070), (5.50, "A+", 0.0092), (4.25, "A", 0.0107),
    (3.00, "A-", 0.0121), (2.50, "BBB", 0.0147), (2.25, "BB+", 0.0174), (2.00, "BB", 0.0221),
    (1.75, "B+", 0.0275), (1.50, "B", 0.0333), (1.25, "B-", 0.0509), (0.80, "CCC", 0.0880),
    (0.65, "CC", 0.1261), (0.20, "C", 0.1600), (-1e9, "D", 0.1900),
]
# Smaller / riskier firms (market cap < ~$5bn) use stricter thresholds.
SYNTHETIC_RATINGS_SMALL = [
    (12.5, "AAA", 0.0059), (9.5, "AA", 0.0070), (7.5, "A+", 0.0092), (6.0, "A", 0.0107),
    (4.5, "A-", 0.0121), (4.0, "BBB", 0.0147), (3.5, "BB+", 0.0174), (3.0, "BB", 0.0221),
    (2.5, "B+", 0.0275), (2.0, "B", 0.0333), (1.5, "B-", 0.0509), (1.25, "CCC", 0.0880),
    (0.8, "CC", 0.1261), (0.5, "C", 0.1600), (-1e9, "D", 0.1900),
]


def synthetic_rating(coverage, small=False, table=None):
    tbl = table or (SYNTHETIC_RATINGS_SMALL if small else SYNTHETIC_RATINGS)
    for thr, rating, spread in tbl:
        if coverage > thr:
            return rating, spread
    return tbl[-1][1], tbl[-1][2]


def compute_wacc(cfg):
    rf = float(cfg["risk_free_rate"])
    erp = float(cfg["equity_risk_premium"])
    t_mar = float(cfg["marginal_tax_rate"])
    E = float(cfg["market_value_equity"])
    D = float(cfg.get("debt", 0))
    de = D / E if E else 0.0

    # beta: either given levered, or bottom-up unlevered (weighted by business values) then relevered
    if "levered_beta" in cfg:
        beta_u = None
        beta_l = float(cfg["levered_beta"])
    else:
        segs = cfg.get("businesses") or [{"name": "core", "weight": 1.0, "unlevered_beta": cfg["unlevered_beta"]}]
        wsum = sum(float(s["weight"]) for s in segs)
        beta_u = sum(float(s["weight"]) * float(s["unlevered_beta"]) for s in segs) / wsum
        beta_l = beta_u * (1 + (1 - t_mar) * de)
    ke = rf + beta_l * erp + float(cfg.get("additional_premium", 0))

    rating = cfg.get("rating")
    spread = cfg.get("default_spread")
    coverage = None
    if spread is None:
        if "ebit" in cfg and "interest_expense" in cfg and float(cfg["interest_expense"]) > 0:
            coverage = float(cfg["ebit"]) / float(cfg["interest_expense"])
            tbl = cfg.get("spread_table")
            if tbl:
                tbl = [(float(a), b, float(c)) for a, b, c in tbl]
            rating, spread = synthetic_rating(coverage, bool(cfg.get("small_firm", False)), tbl)
        else:
            rating, spread = "n/a (no debt)", 0.0
    spread = float(spread)
    country_spread = float(cfg.get("country_default_spread", 0))
    kd_pre = rf + spread + country_spread
    kd_post = kd_pre * (1 - t_mar)
    wd = D / (D + E) if (D + E) else 0
    wacc = ke * (1 - wd) + kd_post * wd
    return dict(rf=rf, erp=erp, beta_u=beta_u, beta_l=beta_l, de=de, ke=ke, coverage=coverage, rating=rating,
                spread=spread, kd_pre=kd_pre, kd_post=kd_post, wd=wd, wacc=wacc)


def report_wacc(cfg, r):
    L = [f"# Cost of capital: {cfg.get('company', '')}\n", "| Input | Value |", "|---|---|",
         f"| Risk-free rate | {pct(r['rf'])} |", f"| Equity risk premium | {pct(r['erp'])} |"]
    if r["beta_u"] is not None:
        L.append(f"| Unlevered (bottom-up) beta | {r['beta_u']:.3f} |")
    L += [f"| D/E (market) | {pct(r['de'])} |", f"| Levered beta | {r['beta_l']:.3f} |",
          f"| **Cost of equity** | **{pct(r['ke'])}** |"]
    if r["coverage"] is not None:
        L.append(f"| Interest coverage | {r['coverage']:.2f}x |")
    L += [f"| Rating (actual or synthetic) | {r['rating']} |", f"| Default spread | {pct(r['spread'])} |",
          f"| Pre-tax cost of debt | {pct(r['kd_pre'])} |", f"| After-tax cost of debt | {pct(r['kd_post'])} |",
          f"| Debt weight D/(D+E) | {pct(r['wd'])} |", f"| **Cost of capital** | **{pct(r['wacc'])}** |"]
    return "\n".join(L)


# ---------------------------------------------------------------------------
# R&D capitalization
# ---------------------------------------------------------------------------


def capitalize_rnd(cfg):
    """expenses: list, most recent first: [current, year-1, year-2, ...]; life: amortizable life in years."""
    exp = [float(x) for x in cfg["expenses"]]
    life = int(cfg["life"])
    if len(exp) < life + 1:
        sys.exit(f"error: need {life + 1} years of expenses (current + {life} prior)")
    asset = 0.0
    amort = 0.0
    detail = []
    for i, e in enumerate(exp[: life + 1]):
        unamort = max(0.0, 1 - i / life)
        a = e / life if i >= 1 else 0.0
        asset += e * unamort
        amort += a
        detail.append(dict(year=-i, expense=e, unamortized_fraction=unamort, unamortized=e * unamort, amortization=a))
    adj = exp[0] - amort
    out = dict(research_asset=asset, amortization=amort, ebit_adjustment=adj, detail=detail)
    if "ebit" in cfg:
        out["adjusted_ebit"] = float(cfg["ebit"]) + adj
    return out


def report_rnd(cfg, r):
    L = ["# R&D capitalization\n", "| Year | Expense | Unamortized % | Unamortized | Amortization this year |",
         "|---|---|---|---|---|"]
    for d in r["detail"]:
        L.append(f"| {d['year']} | {num(d['expense'])} | {pct(d['unamortized_fraction'], 0)} | {num(d['unamortized'])} | {num(d['amortization'])} |")
    L += ["", f"Research asset (add to invested capital and book equity): {num(r['research_asset'])}",
          f"Amortization this year: {num(r['amortization'])}",
          f"EBIT adjustment (+ current R&D - amortization): {num(r['ebit_adjustment'])}"]
    if "adjusted_ebit" in r:
        L.append(f"Adjusted EBIT: {num(r['adjusted_ebit'])}")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Employee options (Black-Scholes, dilution adjusted)
# ---------------------------------------------------------------------------


def _ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs_call(S, K, T, r, sigma, q=0.0):
    if T <= 0 or sigma <= 0:
        return max(0.0, S - K)
    d1 = (math.log(S / K) + (r - q + sigma ** 2 / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    return S * math.exp(-q * T) * _ncdf(d1) - K * math.exp(-r * T) * _ncdf(d2)


def value_options(cfg):
    S = float(cfg["value_per_share"])
    n_opt = float(cfg["options_outstanding"])
    n_sh = float(cfg["shares_outstanding"])
    K = float(cfg["average_strike"])
    T = float(cfg["average_maturity_years"])
    r = float(cfg["risk_free_rate"])
    sigma = float(cfg["volatility"])
    q = float(cfg.get("dividend_yield", 0))
    # dilution adjustment: S_adj = (S*n + C*n_opt) / (n + n_opt), solved by iteration
    c = bs_call(S, K, T, r, sigma, q)
    for _ in range(100):
        s_adj = (S * n_sh + c * n_opt) / (n_sh + n_opt)
        c_new = bs_call(s_adj, K, T, r, sigma, q) * n_sh / (n_sh + n_opt)
        if abs(c_new - c) < 1e-9:
            break
        c = c_new
    return dict(value_per_option=c, total=c * n_opt)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["value", "ddm", "wacc", "rnd", "options"])
    ap.add_argument("input", help="JSON input file")
    ap.add_argument("--json", action="store_true", help="print JSON instead of markdown")
    ap.add_argument("--no-sensitivity", action="store_true")
    a = ap.parse_args()
    with open(a.input) as fh:
        cfg = json.load(fh)

    if a.command == "value":
        r = value_fcff(cfg)
        sens = {} if a.no_sensitivity else sensitivity(cfg)
        print(json.dumps(dict(result=r, sensitivity=sens), indent=2) if a.json else report_fcff(cfg, r, sens))
    elif a.command == "ddm":
        r = value_ddm(cfg)
        print(json.dumps(r, indent=2) if a.json else report_ddm(cfg, r))
    elif a.command == "wacc":
        r = compute_wacc(cfg)
        print(json.dumps(r, indent=2) if a.json else report_wacc(cfg, r))
    elif a.command == "rnd":
        r = capitalize_rnd(cfg)
        print(json.dumps(r, indent=2) if a.json else report_rnd(cfg, r))
    elif a.command == "options":
        r = value_options(cfg)
        print(json.dumps(r, indent=2) if a.json else
              f"Value per option: {r['value_per_option']:.4f}\nTotal option value (subtract from equity): {r['total']:,.2f}")


if __name__ == "__main__":
    main()

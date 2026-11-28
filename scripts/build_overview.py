"""Build the one-page overview (docs/overview.pdf, docs/overview.png) from outputs/ and the
workbook regression log. Every number on the page is read from those files.

The project is hypothetical: inputs in examples/ are not a real project or market terms.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from _page import AXIS, BAD, BLUE, INK2, M, W, WARN, Page

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
REPO_URL = "github.com/narasimhamungi/project-finance-model"
LABEL = {"sponsor": "Sponsor", "base": "Base", "downside": "Downside", "delay_6m": "6-month delay"}


def main() -> None:
    cases = pd.read_csv(OUT / "cases.csv").set_index("case")
    be = pd.read_csv(OUT / "breakevens.csv")
    sched = pd.read_csv(OUT / "debt_schedule.csv")
    grid = pd.read_csv(OUT / "grid.csv")
    size = pd.read_csv(OUT / "sizing_sensitivity.csv")
    log = pd.read_csv(ROOT / "excel" / "regression" / "libreoffice_log.csv")
    cfg = json.loads(next((ROOT / "examples").glob("*.json")).read_text())
    thr = {"payment": 1.0, "default": cfg.get("default_dscr", 1.05), "lock-up": cfg.get("lockup_dscr", 1.15)}
    passed = log["runner_pass"].astype(str).str.upper().eq("TRUE")
    rev = be[be["lever"] == "revenue_haircut"].set_index("dscr_level")["breakeven"]
    opx = be[be["lever"] == "opex_increase"].set_index("dscr_level")["breakeven"]
    sp, dn, dl = cases.loc["sponsor"], cases.loc["downside"], cases.loc["delay_6m"]

    p = Page("Project finance model: sculpted debt under stress",
             "A cash-flow model of a project financing. Senior debt is sized on the sponsor case, repayments are "
             "sculpted to a target DSCR, and the debt is then frozen while operating stresses run against it. Built "
             "twice, in Python and in Excel formulas, and reconciled. The project is hypothetical.")
    y = p.flow(["Sponsor case\ncash flow\navailable for debt", "Size debt: lower\nof DSCR and\ngearing limits",
                "Sculpt repayments\nto the target\nDSCR", "Freeze the debt", "Stress cases,\ngrid and\nbreakevens",
                "Excel twin,\nreconciled\ncase by case"], p.y0)
    y = p.tiles([(f"{rev[1.0]:.1%}", "revenue fall the frozen debt\ntakes before DSCR hits 1.00x"),
                 (f"{dn['min_dscr']:.2f}x", "minimum DSCR in the downside;\nno debt service missed"),
                 (f"{dl['min_dscr']:.2f}x", "year-1 DSCR with a 6-month\nconstruction delay"),
                 (f"{passed.sum()} of {len(passed)}", "Excel-vs-Python checks\npassed (LibreOffice)")], y + 5)

    # chart 1: sculpted schedule
    a1 = p.chart(M + 8, y + 13, 78, 40, "Sponsor case: cash flow vs debt service (m)")
    a1.bar(sched["operating_year"], sched["cfads"], color="#b6d5f8", width=0.75, label="cash flow for debt service")
    a1.bar(sched["operating_year"], sched["debt_service"], color=BLUE, width=0.45, label="debt service")
    a1.legend(fontsize=6.1, frameon=False, loc="upper left")
    a1.set_xlabel("operating year", fontsize=6.3)
    a1.set_ylim(0, sched["cfads"].max() * 1.3)
    a1.text(sched["operating_year"].iloc[-1], sched["cfads"].max() * 1.22,
            f"DSCR {sched['dscr'].iloc[0]:.2f}x every year", ha="right", fontsize=6.2, color=INK2)

    # chart 2: minimum DSCR by case
    a2 = p.chart(118, y + 13, W - M - 118, 40, "Minimum DSCR by case", grid="x")
    order = [c for c in LABEL if c in cases.index][::-1]
    for i, c in enumerate(order):
        v = cases.loc[c, "min_dscr"]
        a2.barh(i, v, color=BAD if v < thr["payment"] else (WARN if v < thr["lock-up"] else BLUE), height=0.55)
        a2.text(v + 0.02, i, f"{v:.2f}x", va="center", fontsize=6.2)
    for v in thr.values():
        a2.axvline(v, color=AXIS, ls="--", lw=0.8)
    a2.set_xlabel("dashed: " + ", ".join(f"{v:.2f}x {k}" for k, v in thr.items()), fontsize=6.0)
    a2.set_yticks(range(len(order)), [LABEL[c] for c in order], fontsize=6.4)
    a2.set_xlim(0, 1.6)
    a2.tick_params(axis="y", length=0)
    a2.spines["left"].set_visible(False)

    # chart 3: stress grid heatmap
    y2 = y + 13 + 40 + 15
    piv = grid.pivot(index="opex_increase", columns="revenue_haircut", values="min_dscr").sort_index(ascending=False)
    a3 = p.chart(M + 8, y2, 78, 40, "Minimum DSCR: revenue fall x opex rise", grid=None)
    a3.imshow(piv.values, cmap="Blues", aspect="auto", vmin=0.6, vmax=1.6)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            a3.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=5.8,
                    color="white" if v > 1.2 else "#191919", weight="bold" if v < 1.0 else "normal")
    a3.set_xticks(range(piv.shape[1]), [f"-{c:.0%}" if c else "0%" for c in piv.columns])
    a3.set_yticks(range(piv.shape[0]), [f"+{r:.0%}" if r else "0%" for r in piv.index])
    a3.set_xlabel("revenue", fontsize=6.3)
    a3.set_ylabel("opex", fontsize=6.3)

    # chart 4: sizing sensitivity
    a4 = p.chart(118, y2, W - M - 118, 40, "Debt raised by interest rate (m)")
    bars = a4.bar([f"{r:.0%}" for r in size["debt_rate"]], size["debt"], color=BLUE, width=0.55)
    for b, (_, r) in zip(bars, size.iterrows()):
        a4.text(b.get_x() + b.get_width() / 2, b.get_height() + size["debt"].max() * 0.04,
                f"{r['debt']:.0f}\n{r['binding']} binds", ha="center", va="bottom", fontsize=6.0)
    a4.set_ylim(0, size["debt"].max() * 1.35)
    y3 = y2 + 40 + 11

    p.heading("What the stress tests say", M, y3, size=9.5)
    end = p.bullets([
        f"On the frozen debt, revenue can fall {rev[1.0]:.1%} before the minimum DSCR reaches 1.00x, {rev[thr['default']]:.1%} "
        f"to the default level and {rev[thr['lock-up']]:.1%} to lock-up. Opex has far more room ({opx[1.0]:.1%} to 1.00x), "
        f"because it is a small share of revenue.",
        f"The downside case (revenue -{dn['revenue_haircut']:.0%}, opex +{dn['opex_increase']:.0%}, capex overrun "
        f"{dn['capex_overrun']:.0%}) keeps paying debt service but sits in lock-up for {int(dn['lockup_years'])} years, so "
        f"equity takes the hit: IRR {dn['equity_irr']:.1%} against {sp['equity_irr']:.1%} in the sponsor case.",
        f"A 6-month delay does more damage to year-1 coverage ({dl['min_dscr']:.2f}x) than the downside does to any year, "
        f"and leaves a payment shortfall of {dl['total_shortfall']:.2f}m. The model has no reserve account or delay "
        f"damages: that is the gap those protections exist to cover.",
        f"Cheaper debt does not always raise more: at {size['debt_rate'].min():.0%} the gearing cap binds, not the DSCR.",
    ], y3 + 6.5, width=130, size=7.3)
    p.footer("Hypothetical inputs (examples/), not a real project or market terms. The stress cases are an illustrative "
             "layering, not any rating agency's cases or criteria. Built by scripts/build_overview.py from outputs/ and "
             f"excel/regression/. {REPO_URL}", end)
    p.save(ROOT / "docs")


if __name__ == "__main__":
    main()

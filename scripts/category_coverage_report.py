"""Price-tick coverage by Kalshi market category (read-only over data/savehumanity.db).

Classifies series tickers by PREFIX rules (not substrings, to avoid e.g.
KXYTVIEWSHIGH being read as weather). Unclassified series are listed so the
rules can be extended with evidence. Writes reports/coverage/CATEGORY_COVERAGE__e2f2e383.md.
"""
from __future__ import annotations
import collections, re, sqlite3, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "savehumanity.db"
OUT = ROOT / "reports" / "coverage" / "CATEGORY_COVERAGE__e2f2e383.md"

# Order matters: first match wins. Anchored at the start of the series name.
RULES = [
    ("Combo (multivariate)", r"^KXMVE"),
    ("Weather", r"^KX(HIGH|LOW|RAIN|SNOW|TEMP|HURR|TORNADO|CLIMATE)"),
    ("Crypto", r"^KX(BTC|ETH|SOL|XRP|DOGE|CRYPTO|COIN)"),
    ("Sports", r"^KX(NBA|NFL|NCAA|NHL|MLB|WNBA|UFC|PGA|F1|MLS|ESOCCER|ESPORTS|EPL|EFL|ENG|SOCCER|TENNIS|GOLF)"),
    ("Economics/finance", r"^KX(CPI|FED|GDP|UNEMP|FEDFUNDS|INX|NASDAQ|SP500|GOLD|OIL|WTI|NATGAS|COPPER|EGG|PAYROLL|JOBS|TRADEDEF|U3|LFPR|NOMG)"),
    ("Politics/elections", r"^KX(PRES|SENATE|HOUSE|GOV|ELECT|CONGRESS|PARTY|CABINET|SCOTUS|MAYOR|STATERACE|SENATERACE)"),
    ("Mentions/culture", r"^KX(MENTION|YTVIEWS|YOUTUBE|TWEET|SAY|ALBUM|MOVIE|OSCAR|GRAMMY|EMMY|SPOTIFY|NETFLIX|BOXOFFICE)"),
    ("Tech/science", r"^KX(SPACE|LAUNCH|AI|OPENAI|NASA|MARS|ELON|SCIENCE|TECH)"),
]
RX = [(name, re.compile(rx)) for name, rx in RULES]


def classify(series: str) -> str:
    for name, rx in RX:
        if rx.search(series):
            return name
    return "Unclassified"


def main() -> int:
    if not DB.exists():
        print("no DB"); return 1
    c = sqlite3.connect(str(DB))
    per_series = collections.Counter()
    tickers = collections.Counter()
    for ticker, n in c.execute("select ticker, count(*) from price_ticks group by ticker"):
        series = (ticker or "").split("-")[0]
        per_series[series] += n
        tickers[series] += 1
    cat_ticks = collections.Counter(); cat_series = collections.Counter()
    cat_members = collections.defaultdict(list)
    for s, n in per_series.items():
        k = classify(s)
        cat_ticks[k] += n; cat_series[k] += 1; cat_members[k].append((n, s))
    total = sum(per_series.values())
    lines = [
        "# Price-tick coverage by market category (e2f2e383)",
        "",
        f"Generated {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} from `data/savehumanity.db` (read-only). "
        f"Total price ticks: **{total:,}** across **{len(per_series):,}** series.",
        "",
        "Classification uses series-name prefix rules in `scripts/category_coverage_report.py`. "
        "`Unclassified` series are listed below so rules can be extended with evidence.",
        "",
        "| Category | Series | Price ticks | Share |",
        "|---|---:|---:|---:|",
    ]
    for k, n in sorted(cat_ticks.items(), key=lambda x: -x[1]):
        lines.append(f"| {k} | {cat_series[k]:,} | {n:,} | {n / total:.1%} |")
    lines += ["", "## Top 15 series by ticks (per category)", ""]
    for k in sorted(cat_members, key=lambda x: -cat_ticks[x]):
        top = sorted(cat_members[k], reverse=True)[:15]
        lines.append(f"**{k}**")
        lines.append("")
        lines.append("| Series | Ticks |")
        lines.append("|---|---:|")
        for n, s in top:
            lines.append(f"| `{s}` | {n:,} |")
        lines.append("")
    lines += ["## Caveats", "",
              "- Ticks are snapshots of the demo order book, not executed trades.",
              "- Combo (MVE) series are multivariate parlays; treated separately.",
              "- Sports tickers are present in the data, but Kalshi DEMO sports trading is geo-restricted from the Actions runner (issue #110), so no sports orders can be placed from this runner.",
              ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines))
    print(f"wrote {OUT.relative_to(ROOT)}: {total} ticks, {len(per_series)} series")
    return 0


if __name__ == "__main__":
    sys.exit(main())

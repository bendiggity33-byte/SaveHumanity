/* app — dual-surface dashboard renderer.
   Surfaces are physically separate files and separate data documents:
   projection (safe) and bets (gated). Filenames are hash-unique; the
   manifest is discovered by scanning ../data/generated/site/. */
(function () {
  "use strict";

  const qs = (s) => document.querySelector(s);
  const el = (tag, text, cls) => {
    const e = document.createElement(tag);
    if (text !== undefined && text !== null) e.textContent = String(text);
    if (cls) e.className = cls;
    return e;
  };
  const pct = (v, d) => (v === null || v === undefined) ? "n/a" : v.toFixed(d === undefined ? 3 : d);

  async function loadManifest() {
    // try the canonical deterministic name first, then scan the directory
    const attempts = [
      "../data/generated/site/dashboard-manifest__12fd16f0b023.json",
    ];
    for (const url of attempts) {
      try {
        const r = await fetch(url);
        if (r.ok) return await r.json();
      } catch (e) { /* continue */ }
    }
    // fallback: index listing (GitHub Pages / file servers)
    try {
      const r = await fetch("../data/generated/site/");
      if (r.ok) {
        const t = await r.text();
        const m = t.match(/dashboard-manifest__[0-9a-f]{12}\.json/);
        if (m) {
          const r2 = fetch("../data/generated/site/" + m[0]);
          const rr = await r2;
          if (rr.ok) return await rr.json();
        }
      }
    } catch (e) { /* continue */ }
    return null;
  }

  async function loadJson(rel) {
    const r = await fetch("../" + rel);
    if (!r.ok) throw new Error("failed " + rel);
    return await r.json();
  }

  function setBanner(data) {
    const b = qs("#env-banner");
    if (b) b.textContent = "environment: " + (data.environment || "unknown") +
      (data.environment === "mock-sandbox"
        ? " — offline mock exchange (sandbox egress to Kalshi blocked); live demo runs via GitHub Actions with secrets"
        : " — Kalshi demo API via GitHub Actions");
    const g = qs("#gen-at");
    if (g && data.generated_at_s) g.textContent = new Date(data.generated_at_s * 1000).toISOString();
    const st = qs("#settlement-stamp");
    if (st && data.settlement_stamp) st.textContent = data.settlement_stamp;
  }

  function renderProjection(proj) {
    setBanner(proj);
    const tb = qs("#candidates-table tbody");
    const rows = (proj.candidates || []).slice().sort((a, b) => b.disagreement - a.disagreement);
    const ds = rows.map(c => c.disagreement);
    const s = qs("#disagreement-summary");
    if (s && rows.length) {
      const mean = ds.reduce((x, y) => x + y, 0) / ds.length;
      s.textContent = mean.toFixed(3) + " mean | " + Math.max(...ds).toFixed(3) +
        " max over " + rows.length + " markets (headline: high disagreement = low confidence)";
    }
    for (const c of rows) {
      const tr = el("tr");
      tr.appendChild(el("td", c.ticker));
      tr.appendChild(el("td", c.event_type));
      tr.appendChild(el("td", c.price_c + "c"));
      tr.appendChild(el("td", pct(c.p_power)));
      tr.appendChild(el("td", pct(c.p_market_anchored)));
      tr.appendChild(el("td", pct(c.disagreement), c.disagreement > 0.08 ? "bad" : "good"));
      tr.appendChild(el("td", pct(c.p_blend)));
      tr.appendChild(el("td", (c.edge_c === null || c.edge_c === undefined ? "n/a" : c.edge_c + "c"),
        c.edge_c >= 3 ? "good" : ""));
      tr.appendChild(el("td", c.n_sims));
      tb.appendChild(tr);
    }
    const wt = qs("#weather-table tbody");
    for (const w of (proj.weather || [])) {
      const tr = el("tr");
      tr.appendChild(el("td", w.city));
      tr.appendChild(el("td", ">= " + w.threshold_f + "F"));
      tr.appendChild(el("td", w.forecast_high_f + "F"));
      tr.appendChild(el("td", (w.bias_f === null || w.bias_f === undefined ? "-" : (-w.bias_f).toFixed(1))));
      tr.appendChild(el("td", pct(w.p_over)));
      tr.appendChild(el("td", w.market_yes_c + "c"));
      tr.appendChild(el("td", w.edge_c + "c", w.edge_c >= 5 ? "good" : ""));
      wt.appendChild(tr);
    }
    const pl = qs("#parlays");
    const P = proj.parlays || {};
    if (P && P.parlays && P.parlays.length) {
      const qual = el("p", "Qualifying legs (>= 9/10 clearance): " +
        (P.qualifying || []).map(l => l.player + " " + l.stat + " " + l.line).join(", "));
      pl.appendChild(qual);
      for (const p of P.parlays.slice(0, 5)) {
        const d = el("div", null, "card");
        d.appendChild(el("h3", (p.legs || []).map(l => l.player + " " + l.stat + ">=" + l.line).join(" + ")));
        d.appendChild(el("p", "rho-priced " + pct(p.rho_adjusted) + " vs naive product " +
          pct(p.naive_product) + " (gain " + pct(p.correlation_gain) + "); market naive " +
          pct(p.market_naive_product) + "; EV " + pct(p.ev_vs_market)));
        pl.appendChild(d);
      }
    } else {
      pl.appendChild(el("p", "No qualifying 9-of-10 legs today."));
    }
  }

  function renderBets(bets) {
    setBanner(bets);
    const pt = qs("#portfolio-table tbody");
    const p = bets.portfolio || {};
    const cells = [
      ["balance", "$" + (p.balance_dollars || 0).toFixed(2)],
      ["total P&L", "$" + (p.total_pnl_dollars || 0).toFixed(2)],
      ["ROI", (p.roi_pct === null || p.roi_pct === undefined ? "n/a" : p.roi_pct + "%")],
      ["orders", p.n_orders], ["filled", p.n_filled], ["settled", p.n_settled],
      ["win rate", (p.win_rate === null || p.win_rate === undefined ? "n/a" : (100 * p.win_rate).toFixed(1) + "%")],
    ];
    for (const [k, v] of cells) {
      const tr = el("tr");
      tr.appendChild(el("td", k, "k"));
      tr.appendChild(el("td", v, "v"));
      pt.appendChild(tr);
    }
    const tb = qs("#trades-table tbody");
    const trades = (bets.trades || []).slice().sort((a, b) => (b.pnl_c || -1e9) - (a.pnl_c || -1e9));
    const det = qs("#trade-details");
    for (const t of trades) {
      const tr = el("tr");
      tr.appendChild(el("td", t.ticker));
      tr.appendChild(el("td", t.event_type));
      tr.appendChild(el("td", (t.side || "").toUpperCase()));
      tr.appendChild(el("td", t.price_c + "c"));
      tr.appendChild(el("td", t.contracts));
      tr.appendChild(el("td", t.n_gates_passed + "/" + t.n_gates));
      tr.appendChild(el("td", t.result || "open"));
      const pl = (t.pnl_c === null || t.pnl_c === undefined) ? "open" :
        "$" + (t.pnl_c / 100).toFixed(2);
      tr.appendChild(el("td", pl, t.pnl_c > 0 ? "good" : (t.pnl_c < 0 ? "bad" : "")));
      const btn = el("button", "gates & reasoning");
      btn.onclick = () => toggleDetail(t.ticker);
      const td = el("td"); td.appendChild(btn); tr.appendChild(td);
      tb.appendChild(tr);
      const card = el("div", null, "card detail");
      card.id = "detail-" + t.ticker;
      card.style.display = "none";
      card.appendChild(el("p", "Entry: " + (t.entry_reasoning || "")));
      card.appendChild(el("p", "Exit: " + (t.exit_reasoning || "")));
      card.appendChild(el("p", "Estimators: A=" + t.p_power + " B=" + t.p_market_anchored +
        " disagreement=" + t.disagreement + " blend=" + t.p_blend));
      card.appendChild(el("p", "Sizing: " + (t.sizing_reason || "")));
      const gt = el("table");
      gt.appendChild(el("thead"));
      for (const g of (t.gate_results || [])) {
        const r = el("tr", null, g.passed ? "good" : "bad");
        r.appendChild(el("td", (g.passed ? "PASS" : "FAIL") + (g.critical ? "*" : "")));
        r.appendChild(el("td", g.gate));
        r.appendChild(el("td", g.reason));
        gt.appendChild(r);
      }
      card.appendChild(gt);
      det.appendChild(card);
    }
    const lt = qs("#league-table tbody");
    const bt = bets.backtest_summary || {};
    const roiBy = bt.roi_by_league || {};
    const bl = bt.by_league || {};
    const order = Object.keys(bl).sort();
    for (const lg of order) {
      const tr = el("tr");
      tr.appendChild(el("td", lg));
      tr.appendChild(el("td", bl[lg] ? bl[lg].brier : "n/a"));
      tr.appendChild(el("td", bl[lg] ? bl[lg].n : 0));
      tr.appendChild(el("td", roiBy[lg] ? roiBy[lg].n_trades : 0));
      tr.appendChild(el("td", roiBy[lg] && roiBy[lg].roi_pct !== null ? roiBy[lg].roi_pct + "%" : "n/a",
        roiBy[lg] && roiBy[lg].roi_pct > 0 ? "good" : "bad"));
      lt.appendChild(tr);
    }
    const rt = qs("#rejections-table tbody");
    for (const r of (bets.rejections || []).slice(0, 40)) {
      const tr = el("tr");
      tr.appendChild(el("td", r.ticker));
      tr.appendChild(el("td", r.event_type));
      tr.appendChild(el("td", (r.price_c || 0) + "c"));
      tr.appendChild(el("td", (r.edge_c === null || r.edge_c === undefined) ? "-" : r.edge_c + "c"));
      tr.appendChild(el("td", r.gate_ratio));
      tr.appendChild(el("td", ((r.concerns || ["-"])[0] || "").slice(0, 90)));
      rt.appendChild(tr);
    }
    const gt2 = qs("#gates-table tbody");
    for (const g of (bets.gate_stats || [])) {
      const tr = el("tr");
      tr.appendChild(el("td", g.gate));
      tr.appendChild(el("td", g.evaluated));
      tr.appendChild(el("td", g.passed));
      tr.appendChild(el("td", g.pass_rate));
      gt2.appendChild(tr);
    }
    const lim = qs("#limitations");
    for (const l of (bets.limitations || [])) {
      lim.appendChild(el("li", l.id + " — " + l.title + " (" + l.status + "): " + l.detail));
    }
    const fl = qs("#flagged");
    for (const f of (bets.flagged || [])) {
      fl.appendChild(el("li", f.id + " — " + f.title + ": " + f.detail + " [source: " + f.source + "]"));
    }
    const qn = qs("#questions");
    for (const q of (bets.questions || [])) qn.appendChild(el("li", q));
    const si = qs("#selfimprove");
    const S = bets.selfimprove || {};
    for (const a of (S.applied || [])) si.appendChild(el("li", "APPLIED: " + a.param + " " + a.current + " -> " + a.proposed + " (" + a.rationale + ")"));
    for (const rj of (S.rejected || [])) si.appendChild(el("li", "REJECTED: " + (rj.param || rj.id) + " — " + rj.rationale));
    for (const sg of (S.suggestions || [])) si.appendChild(el("li", "SUGGESTION: " + sg.rationale));
    if (!(S.applied || []).length && !(S.suggestions || []).length) si.appendChild(el("li", "no changes this cycle"));
    const rl = qs("#report-link");
    if (rl) {
      const a = document.createElement("a");
      a.href = "../../" + (bets.report_md || "");
      a.textContent = bets.report_md ? "open markdown report" : "report path unavailable";
      rl.appendChild(a);
    }
  }

  function toggleDetail(ticker) {
    const d = document.getElementById("detail-" + ticker);
    if (d) d.style.display = (d.style.display === "none") ? "block" : "none";
  }

  async function main() {
    const manifest = await loadManifest();
    if (!manifest) {
      document.body.prepend(el("p", "manifest not found — run the cycle first", "error"));
      return;
    }
    const surface = document.body.dataset.surface;
    try {
      const data = await loadJson(surface === "projection" ? manifest.files.projection : manifest.files.bets);
      if (surface === "projection") renderProjection(data);
      else renderBets(data);
    } catch (e) {
      document.body.prepend(el("p", "failed to load surface data: " + e.message, "error"));
    }
  }
  main();
})();

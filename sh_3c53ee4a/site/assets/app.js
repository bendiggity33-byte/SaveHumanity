"use strict";
// Renders the two STRICTLY SEPARATED surfaces. Projection pages load only
// projection.json; the Bets page loads only bets.json. They never merge.
function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function fmt(x, d = 3) { return (x === null || x === undefined) ? "—" : Number(x).toFixed(d); }
async function loadJSON(path) {
  const r = await fetch(path, { cache: "no-store" });
  if (!r.ok) throw new Error(`HTTP ${r.status} for ${path}`);
  return r.json();
}
function table(headers, rows) {
  const th = headers.map((h) => `<th>${esc(h)}</th>`).join("");
  const trs = rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("");
  return `<table><thead><tr>${th}</tr></thead><tbody>${trs}</tbody></table>`;
}
function gateDetailsHTML(report) {
  if (!report) return "";
  const rows = (report.results || []).map((g) =>
    `<tr><td>${esc(g.gate_id)}${g.mandatory ? " ★" : ""}</td><td>${esc(g.name)}</td>` +
    `<td class="${g.passed ? "pass" : "fail"}">${g.passed ? "PASS" : "FAIL"}</td>` +
    `<td>${esc(g.value)}</td><td>${esc(g.threshold)}</td><td>${esc(g.reason)}</td></tr>`).join("");
  return `<details><summary>Gates ${report.passed_count}/${report.total_gates} (★ = mandatory)</summary>` +
    `<table><thead><tr><th>Gate</th><th>Name</th><th>Verdict</th><th>Value</th><th>Threshold</th><th>Reasoning</th></tr></thead><tbody>${rows}</tbody></table></details>`;
}

async function renderProjection() {
  const el = document.getElementById("content");
  try {
    const d = await loadJSON("data/projection.json");
    let html = `<p><span class="badge proj">PROJECTION surface — safe to publish</span> ` +
      `<span class="dim">generated ${esc(d.generated_at)} · ${esc(d.data_label)}</span></p>`;
    html += `<p class="dim">${esc(d.headline_rule)}</p>`;
    const b = d.injuries_banner || {};
    if (b.revision_iso) {
      html += `<div class="banner"><strong>Injury report:</strong> revision <code>${esc(b.revision_iso)}</code> · ` +
        `retrieved <code>${esc(b.retrieved_iso)}</code><br><span class="small dim">${esc(b.source || b.note || "")}</span></div>`;
    }
    html += `<h2>Estimator disagreement (headline confidence)</h2>`;
    html += table(["Candidate", "Disagreement |↓=safer|", "Blend underneath (reference only)", "Model prob", "Market de-vigged"],
      (d.projections || []).map((p) => [
        esc(p.candidate_id),
        `<strong>${fmt(p.disagreement_headline)}</strong>`,
        fmt(p.estimators && p.estimators.blend_prob_home_win_underneath !== undefined
          ? p.estimators.blend_prob_home_win_underneath
          : (p.estimators || {}).blend_prob_underneath),
        fmt(p.sim && (p.sim.prob_home_win_sim ?? p.sim.prob_over_sim)),
        fmt(p.sim && p.estimators && p.estimators.estimator_b_long_window_prob),
      ]));
    html += `<p class="small dim">Blends are printed UNDERNEATH disagreement by design; the disagreement between the two independent estimators is the confidence signal.</p>`;
    if ((d.parlays || []).length) {
      html += `<h2>Player parlays (9-of-10 legs) — correlated price vs naive product</h2>`;
      html += table(["Leg", "Line", "Marginal P(over)", "Rated with"], d.parlays.flatMap((pl) =>
        pl.legs.map((l) => [esc(l.player), l.line, fmt(l.marginal_prob_over), esc(pl.rho_source || "")])));
      html += d.parlays.map((pl) =>
        `<p><strong>Parlay:</strong> correlated (measured ρ=${fmt(pl.rho_used)}) <code>${fmt(pl.correlated_prob, 4)}</code>` +
        ` vs naive product <code>${fmt(pl.naive_product_prob, 4)}</code> — always shown together.</p>`).join("");
    }
    if ((d.sharp_moves || []).length) {
      html += `<h2>Sharp moves ≥ $0.10</h2>` + table(["Ticker", "Move USD", "Window s", "News search"],
        d.sharp_moves.map((m) => [esc(m.ticker), fmt(m.move_usd, 2), m.window_s, `<a href="${esc(m.news_search_url)}" target="_blank" rel="noopener">search</a>`]));
    }
    el.innerHTML = html;
  } catch (e) { el.innerHTML = `<p class="fail">Could not load data/projection.json (${esc(e.message)}). Run the pipeline to generate it.</p>`; }
}

async function renderBets() {
  const el = document.getElementById("content");
  try {
    const d = await loadJSON("data/bets.json");
    let html = `<p><span class="badge bet">BET surface — gated only (≥75% of 10 gates + mandatory)</span> ` +
      `<span class="dim">generated ${esc(d.generated_at)} · ${esc(d.data_label)}</span></p>`;
    if (!(d.bets || []).length) html += `<p>No gated bets in this snapshot.</p>`;
    for (const bet of d.bets || []) {
      html += `<div class="card"><h3>${esc(bet.candidate_id)} — ${esc(bet.description || "")}</h3>` +
        `<p class="small">Ticker <code>${esc(bet.ticker || "—")}</code> · side <code>${esc(bet.side || "—")}</code> · ` +
        `p_model ${fmt(bet.prob_model)} · p_market(de-vig) ${fmt(bet.prob_market_devigged)} · disagreement ${fmt(bet.disagreement)}</p>` +
        `<p class="small">${esc(bet.reasoning || "")}</p>` +
        (bet.order ? `<p class="small mono">1-unit sizing: ${fmt(bet.order.units, 2)} units → ${bet.order.contracts} contracts @ $${fmt(bet.order.price, 4)} (stake $${fmt(bet.order.stake_usd, 2)}, EV/$1 ${fmt(bet.order.ev_per_dollar, 4)})</p>` : "") +
        `<p class="small">Execution: ${esc((bet.execution && (bet.execution.placed ? "demo order placed" : bet.execution.reason || bet.execution.mode)) || "n/a")}</p>` +
        gateDetailsHTML(bet.gate_report) + `</div>`;
    }
    el.innerHTML = html;
  } catch (e) { el.innerHTML = `<p class="fail">Could not load data/bets.json (${esc(e.message)}).</p>`; }
}

async function renderTrades() {
  const el = document.getElementById("content");
  try {
    const d = await loadJSON("data/trades.json");
    let html = `<p><span class="dim">Full audit list — accepted AND rejected candidates with reasons. ${esc(d.data_label || "")}</span></p>`;
    html += table(["Candidate", "Strategy", "Type", "Ticker", "Side", "p_model", "p_mkt*", "Disagree", "Gates", "GateOK", "Placed?"],
      (d.all_decisions || []).map((x) => [
        esc(x.candidate_id), esc(x.strategy_id), esc(x.event_kind), esc(x.ticker || "—"), esc(x.side || "—"),
        fmt(x.prob_model), fmt(x.prob_market_devigged), fmt(x.disagreement),
        `${(x.gate_report || {}).passed_count ?? "?"}/10`,
        x.allows_trade ? '<span class="pass">YES</span>' : '<span class="fail">no</span>',
        (x.execution && x.execution.placed) ? "demo" : "—",
      ]));
    for (const x of d.all_decisions || []) {
      html += `<div class="card"><h3>${esc(x.candidate_id)}</h3><p class="small">${esc(x.reasoning || "")}</p>${gateDetailsHTML(x.gate_report)}</div>`;
    }
    el.innerHTML = html;
  } catch (e) { el.innerHTML = `<p class="fail">Could not load data/trades.json (${esc(e.message)}).</p>`; }
}

async function renderInjuries() {
  const el = document.getElementById("content");
  try {
    const d = await loadJSON("data/projection.json");
    const b = d.injuries_banner || {};
    el.innerHTML = `<div class="banner"><strong>Latest official injury report</strong><br>` +
      `Revision time: <code>${esc(b.revision_iso || "not loaded")}</code><br>` +
      `Retrieval time: <code>${esc(b.retrieved_iso || "not loaded")}</code><br>` +
      `<span class="small">${esc(b.source || b.note || "")}</span></div>` +
      `<p class="dim small">Every retrieved PDF is stored with its revision timestamp and SHA-256; consecutive reports are diffed for status changes. Out/Questionable players reduce simulated minutes and redistribute production within the team.</p>`;
  } catch (e) { el.innerHTML = `<p class="fail">No injury banner available (${esc(e.message)}).</p>`; }
}

document.addEventListener("DOMContentLoaded", () => {
  const page = document.body.dataset.page || "projection";
  ({ projection: renderProjection, bets: renderBets, trades: renderTrades, injuries: renderInjuries })[page]?.();
});

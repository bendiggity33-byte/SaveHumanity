// SaveHumanity dashboard — projection/bet surfaces are NEVER mixed.
// UID: dashboard_app__sh78276240fe1ac8a1
const $ = s => document.querySelector(s);
document.querySelectorAll('nav button').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('nav button').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  document.querySelectorAll('.surface').forEach(s => s.classList.add('hidden'));
  $('#surface-' + b.dataset.surface).classList.remove('hidden');
}));
function esc(x){return String(x??'—').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
fetch('dashboard_data__sha64c099c19affcc1.json').then(r=>r.json()).then(d=>{
  $('#meta').textContent = `Generated ${d.generated_at} · mode=${d.mode} · demo_only=${d.demo_only} · HCA ${d.hca_points_pinned} pts (${d.hca_source||'measured'})`;
  // injuries banner: revision + retrieval times always visible
  const parts = Object.entries(d.injury_banner||{}).map(([k,v])=>`${k}: revision=${v.revision_time||'unknown'} · retrieved=${v.retrieved_at||'unknown'}`);
  $('#injury-banner').textContent = 'Injury reports — ' + (parts.length?parts.join(' | '):'none collected in this snapshot (see Limitations)');
  $('#hca-note').textContent = d.hca_source==='measured' ? `HCA pinned to measured home-win rate (${d.home_win_rate}).` : 'HCA is a prior fallback (insufficient finals to pin yet — flagged).';
  // PROJECTION surface: disagreement headline, blend underneath
  $('#proj-rows').innerHTML = (d.projections||[]).map(p=>`
    <div class="proj"><div class="headline">${esc(p.ticker)}</div>
    <div>Disagreement (HEADLINE confidence signal): <strong>${p.disagreement==null?'UNAVAILABLE — estimators incomplete':esc(p.disagreement)}</strong></div>
    <div class="muted">Blend underneath: pA=${esc(p.p_a)} · pB=${esc(p.p_b)} · blended=${esc(p.blended_p)} · market=${esc(p.p_market)}</div>
    <div>Price USD: ${esc(p.price)} · seconds since open: ${esc(p.seconds_since_open)} · surface: PROJECTION (not a bet)</div>
    <div class="muted">${esc(p.reasoning)}</div></div>`).join('') || '<p>No projections in snapshot.</p>';
  // BET surface
  if (d.bets && d.bets.length) $('#bet-rows').innerHTML = d.bets.map(b=>`<div class="card"><strong>${esc(b.ticker)}</strong> — ${esc(b.execution)} · units=${esc(b.stake?.units)} · price=${esc(b.price)}<br><span class="muted">${esc(b.reasoning)}</span></div>`).join('');
  $('#ledger-status').textContent = JSON.stringify(d.ledger_chain||{},null,2);
  $('#settled-rows').textContent = (d.settled||[]).length ? JSON.stringify(d.settled,null,2) : 'Nothing settled yet (settlement stamp will appear here from official finals).';
  // ANALYSIS surface
  $('#rankings').innerHTML = '<p class="muted">ROI by event type: '+esc(JSON.stringify(d.rankings||{}))+'</p>';
  $('#jumps').innerHTML = (d.jumps||[]).length ? d.jumps.map(j=>`<div class="card"><strong>${esc(j.ticker)}</strong> ${esc(j.change_usd)} USD in ${esc(j.window_seconds)}s<br>${(j.news_search||[]).map(n=>`<a href="${esc(n.url)}" target="_blank" rel="noopener">${esc(n.label)}</a>`).join(' · ')}</div>`).join('') : '<p>No ≥$0.10 jumps in this window.</p>';
  $('#parlays').textContent = JSON.stringify(d.parlays||[],null,2);
  $('#questions').innerHTML = (d.open_questions||[]).map(q=>`<li>${esc(q)}</li>`).join('');
}).catch(e=>{ $('#meta').textContent='Data failed to load: '+e+' — serve via GitHub Pages/Actions artifact.'; });

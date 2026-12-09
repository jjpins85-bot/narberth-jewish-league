"""One-time port: the Real Life page (../../real-life/pipeline/page.html) adapted to the NJL -> page.html.
Kept for the record; edit page.html directly from now on."""
import sys
src = open(sys.argv[1]).read()
E = []
def rep(a, b, n=1):
    E.append((a, b, n))

# ---- identity ----
rep('<h1>Real Life</h1>', '<h1>Narberth Jewish League</h1>')
rep("const ME = 'Jason', RIVAL = 'Brent';", "const ME = 'Jason Needles', RIVAL = 'Stephen Moss';")
# ---- 2026 tab ----
rep('<b>Last</b> = finishing 12th in the regular season.', '<b>Last</b> = finishing 10th in the regular season.')
rep("const eraTxt = era === 'all' ? '2008–2025' : '2021–2025';", "const eraTxt = era === 'all' ? '2004–2025' : '2021–2025';")
rep("(era === 'all' ? '2014–2025 (the years ESPN kept complete lineups)' : '2021–2025')", "(era === 'all' ? '2017–2025 (the years ESPN kept complete lineups)' : '2021–2025')")
# ---- owners ----
rep('<p class="nj-note">Every owner ranked on nine skills, 2008–2025 (lineups 2018 on; drafting 2009 on; keepers 2010 on; waiver wire 2014 on).',
    '<p class="nj-note">Every owner with three or more finished seasons ranked on nine skills, 2004–2025 (drafting 2005 on, judged against picks at the same draft slot or auction price; lineups 2018 on; waiver wire 2017 on).')
rep('1st at top. Gold dots are championships. 2008 was a 10-team league with a 4-team playoff.', "1st at top. Gold dots are championships. 2004 places 7–10 weren't saved by ESPN.")
rep('const y = d3.scaleLinear([1, 12], [m.t, H - m.b]);', 'const y = d3.scaleLinear([1, 10], [m.t, H - m.b]);')
rep(".data([1, 3, 6, 9, 12]).join('text')", ".data([1, 3, 6, 8, 10]).join('text')")
rep("""    $('#sw-bad').replaceChildren(...tr8.filter((r) => r.kind === 'Weakness').map(li));""",
    """    $('#sw-bad').replaceChildren(...tr8.filter((r) => r.kind === 'Weakness').map(li));
    if (!tr8.length && D('traits').status === 'ok') $('#sw-good').replaceChildren(Object.assign(document.createElement('li'), {textContent: 'Not enough finished seasons yet (three needed).'}));""")
# ---- seasons tab ----
rep(' With keepers, a big fade is often a deadline seller building for next year.', '')
# ---- draft tab ----
rep('<label class="nj-toggle"><input id="dr-keep" type="checkbox"/> Keepers only (board)</label>', '')
rep("""<div class="nj-legend" style="margin-top:var(--cds-gap-sm)"><span><i style="background:color-mix(in srgb,var(--color-ok) 45%,var(--color-panel))"></i>Better than a typical pick there</span><span><i style="background:color-mix(in srgb,var(--color-bad) 45%,var(--color-panel))"></i>Worse</span><span><i style="background:transparent"></i>Keeper</span></div>""",
    """<div class="nj-legend" style="margin-top:var(--cds-gap-sm)"><span><i style="background:color-mix(in srgb,var(--color-ok) 45%,var(--color-panel))"></i>Better than a typical pick there</span><span><i style="background:color-mix(in srgb,var(--color-bad) 45%,var(--color-panel))"></i>Worse</span></div>""")
rep("""<p class="nj-note">2009–2025 (2008 was an offline draft with no real pick order). <b>Avg value</b> = how many spots better (+) or worse (−) your non-keeper picks finished at their position than non-keeper picks taken at the same spot typically do, so the league average is about 0. <b>Late hits</b> = round 8+ picks who finished top 12 at their position. <b>Early busts</b> = round 1–3 picks who finished outside the top 24 (RB/WR) or top 12 (QB/TE). Keeper value is the same measure for keepers. <b>Keeper duds</b> = keepers who scored under 50 points. Click a header to sort.</p>""",
    """<p class="nj-note">2005–2025 (2004 was an offline draft with no real pick order). Snake drafts through 2010, auctions since 2011. A pick's slot is the order it was taken at its position, or in an auction where its price ranked at its position (the most expensive RB is "RB1"). <b>Avg value</b> = how many spots better (+) or worse (−) your QB, RB, WR and TE picks finished at their position than picks at the same slot typically do, so the league average is about 0. <b>Top-pick pts</b> = full-season points of your 1st-round pick or most expensive player. <b>Cheap hits</b> = round 8+ picks or $3-and-under buys who finished top 12 at their position. <b>Early busts</b> = round 1–3 picks or your three priciest players who finished outside the top 24 (RB/WR) or top 12 (QB/TE). <b>Avg $ top pick</b> = what you paid for your most expensive player (auctions). Click a header to sort.</p>""")
rep("""<th class="n" data-field="late_hits">Late hits</th><th class="n" data-field="busts">Early busts</th><th class="n" data-field="keepers">Keepers</th><th class="n" data-field="keeper_value">Keeper value</th><th class="n wide" data-field="keeper_duds">Keeper duds</th>""",
    """<th class="n" data-field="late_hits">Cheap hits</th><th class="n" data-field="busts">Early busts</th><th class="n wide" data-field="top_price">Avg $ top pick</th>""")
rep('<th class="n wide" data-field="r1_pts">1st-rd pts</th>', '<th class="n wide" data-field="r1_pts">Top-pick pts</th>')
rep("""<div class="nj-card" id="steals-card"><h2>Biggest draft steals</h2><p class="nj-note">Non-keeper picks who finished furthest above where players taken at that spot typically finish, 2009–2025.</p>
<div class="nj-scroll"><table id="steals-table"><thead><tr><th class="n">#</th><th>Owner</th><th>Season</th><th>Player</th><th class="n">Rd</th><th class="n">Drafted → finish</th></tr></thead><tbody></tbody></table></div></div>
<div class="nj-card" id="busts-card"><h2>Worst first-round picks</h2><p class="nj-note">Fewest full-season points from a 1st-round pick, 2009–2025.</p>
<div class="nj-scroll"><table id="busts-table"><thead><tr><th class="n">#</th><th>Owner</th><th>Season</th><th>Player</th><th class="n">Pick</th><th class="n">Pts</th></tr></thead><tbody></tbody></table></div></div>
<div class="nj-card" id="bestkeep-card"><h2>Best keepers</h2><p class="nj-note">Keepers who finished furthest above a typical pick in the round they cost.</p>
<div class="nj-scroll"><table id="bestkeep-table"><thead><tr><th class="n">#</th><th>Owner</th><th>Season</th><th>Player</th><th class="n">Rd</th><th class="n">Pos finish</th></tr></thead><tbody></tbody></table></div></div>
<div class="nj-card" id="worstkeep-card"><h2>Keeper regrets</h2><p class="nj-note">Fewest full-season points from a keeper.</p>
<div class="nj-scroll"><table id="worstkeep-table"><thead><tr><th class="n">#</th><th>Owner</th><th>Season</th><th>Player</th><th class="n">Rd</th><th class="n">Pts</th></tr></thead><tbody></tbody></table></div></div>""",
    """<div class="nj-card" id="steals-card"><h2>Biggest draft steals</h2><p class="nj-note">Picks who finished furthest above where players at that slot or price typically finish, 2005–2025.</p>
<div class="nj-scroll"><table id="steals-table"><thead><tr><th class="n">#</th><th>Owner</th><th>Season</th><th>Player</th><th class="n">Rd / $</th><th class="n">Slot → finish</th></tr></thead><tbody></tbody></table></div></div>
<div class="nj-card" id="busts-card"><h2>Worst top picks</h2><p class="nj-note">Fewest full-season points from a team's 1st-round pick (2005–2010) or most expensive player (auctions, 2011–2025).</p>
<div class="nj-scroll"><table id="busts-table"><thead><tr><th class="n">#</th><th>Owner</th><th>Season</th><th>Player</th><th class="n">Rd / $</th><th class="n">Pts</th></tr></thead><tbody></tbody></table></div></div>
<div class="nj-card" id="bestkeep-card"><h2>Best auction bargains</h2><p class="nj-note">Most full-season points from a player bought for $3 or less, 2011–2025.</p>
<div class="nj-scroll"><table id="bestkeep-table"><thead><tr><th class="n">#</th><th>Owner</th><th>Season</th><th>Player</th><th class="n">$</th><th class="n">Pts</th></tr></thead><tbody></tbody></table></div></div>
<div class="nj-card" id="worstkeep-card"><h2>Money pits</h2><p class="nj-note">Fewest full-season points from a $40-plus auction buy, 2011–2025.</p>
<div class="nj-scroll"><table id="worstkeep-table"><thead><tr><th class="n">#</th><th>Owner</th><th>Season</th><th>Player</th><th class="n">$</th><th class="n">Pts</th></tr></thead><tbody></tbody></table></div></div>""")
rep('Perfect weeks are rare for everyone (about 7% of weeks league-wide): with seven bench spots, some bench player usually outscores a starter.',
    'Perfect weeks are rare for everyone (about 6% of weeks league-wide): with seven bench spots, some bench player usually outscores a starter.')
rep("""<p class="nj-lead">Every trade since 2018 (ESPN has no trade history before that). In each deal, the team with the much better playoff odds at the time (25+ points higher) is the <b>buyer</b> and the other the <b>seller</b>; closer deals are even swaps. ★ = the player was kept by his new team the next season. ☆ = re-drafted by his new team in 2026, so probably kept (the keeper list stops at 2025).</p>""",
    """<p class="nj-lead">Every trade since 2018 (ESPN has no trade history before that). Trading is rare in this league. In each deal, the team with the much better playoff odds at the time (25+ points higher) is the <b>buyer</b> and the other the <b>seller</b>; closer deals are even swaps.</p>""")
rep("""<div class="nj-card nj-tile"><div class="nj-lbl">Future keepers traded</div><div class="nj-big" id="tt-k">—</div><div class="nj-sub" id="tt-k-sub">—</div></div>""",
    """<div class="nj-card nj-tile"><div class="nj-lbl">Most trades</div><div class="nj-big" id="tt-k">—</div><div class="nj-sub" id="tt-k-sub">—</div></div>""")
rep("""<p class="nj-note">Trades since 2018 by owner. Future keepers landed = players received in a trade who were kept the next season (★ only). Buyer playoff trips counts seasons where the owner bought and then made the playoffs.</p>""",
    """<p class="nj-note">Trades since 2018 by owner. Starter pts in / out = points the players received (or given up) scored as starters for their new team the rest of that regular season. Bought → playoffs counts seasons where the owner bought and then made the playoffs.</p>""")
rep("""<th class="n" data-field="keepers_in">Future keepers landed</th><th class="n wide" data-field="keepers_out">Future keepers given up</th>""",
    """<th class="n" data-field="pts_in">Starter pts in</th><th class="n wide" data-field="pts_out">Starter pts out</th>""")
rep("""{f: 'even', cls: 'n wide'}, {f: 'keepers_in', cls: 'n'}, {f: 'keepers_out', cls: 'n wide'}, {f: 'buy_po', cls: 'n wide'}]""",
    """{f: 'even', cls: 'n wide'}, {f: 'pts_in', cls: 'n', fmt: (v) => num(v, 0)}, {f: 'pts_out', cls: 'n wide', fmt: (v) => num(v, 0)}, {f: 'buy_po', cls: 'n wide'}]""")
# calcs
rep("""dash.calc('draftOwners', {inputs: ['draft'], title: 'Draft report card by owner',
  description: 'Per owner, 2009–2025 drafts: average position value of non-keeper picks (position draft rank minus position finish rank), average full-season points of 1st-round picks, late-round hits (round 8+, top 12 at position), early busts (round 1–3, outside top 24 RB/WR or top 12 QB/TE), keepers, keeper value and keepers who scored under 50 points.',
  fn: (draft) => {
    const by = {};
    for (const r of draft) {
      const y = +r.season; if (y < 2009 || y > 2025) continue;
      const o = by[r.owner] = by[r.owner] || {owner: r.owner, yrs: new Set(), v: 0, vn: 0, r1: 0, r1n: 0, late: 0, bust: 0, k: 0, kv: 0, kvn: 0, kd: 0};
      o.yrs.add(y);
      const pv = (r.value_vs_typical == null || r.value_vs_typical === '') ? null : +r.value_vs_typical, fin = (r.pos_finish_rank == null || r.pos_finish_rank === '') ? 999 : +r.pos_finish_rank, rd = +r.round, pos = r.position;
      if (r.keeper === 'Y') { o.k++; if (pv != null) { o.kv += pv; o.kvn++; } if (+r.season_pts < 50) o.kd++; continue; }
      if (pv != null && ['QB', 'RB', 'WR', 'TE'].includes(pos)) { o.v += pv; o.vn++; }
      if (rd === 1) { o.r1 += +r.season_pts; o.r1n++; }
      if (rd >= 8 && fin <= 12 && ['QB', 'RB', 'WR', 'TE'].includes(pos)) o.late++;
      if (rd <= 3 && (((pos === 'RB' || pos === 'WR') && fin > 24) || ((pos === 'QB' || pos === 'TE') && fin > 12))) o.bust++;
    }
    const r1 = (x) => Math.round(x * 10) / 10;
    return Object.values(by).map((o) => ({owner: o.owner, drafts: o.yrs.size, avg_value: o.vn ? r1(o.v / o.vn) : null, r1_pts: o.r1n ? r1(o.r1 / o.r1n) : null,
      late_hits: o.late, busts: o.bust, keepers: o.k, keeper_value: o.kvn ? r1(o.kv / o.kvn) : null, keeper_duds: o.kd})).sort((a, b) => (b.avg_value ?? -99) - (a.avg_value ?? -99));
  }});""",
    """dash.calc('draftOwners', {inputs: ['draft'], title: 'Draft report card by owner',
  description: 'Per owner, 2005–2025 drafts (snake through 2010, auction since): average position value of QB/RB/WR/TE picks (expected position finish for that draft slot or auction price minus actual finish), average full-season points of the 1st-round pick or most expensive player, cheap hits (round 8+ or $3 and under, top 12 at position), early busts (round 1–3 or three priciest, outside top 24 RB/WR or top 12 QB/TE) and average price of the most expensive player.',
  fn: (draft) => {
    const by = {};
    for (const r of draft) {
      const y = +r.season; if (y < 2005 || y > 2025 || r.draft_type === 'Offline') continue;
      const o = by[r.owner] = by[r.owner] || {owner: r.owner, yrs: new Set(), v: 0, vn: 0, r1: 0, r1n: 0, late: 0, bust: 0, tp: 0, tpn: 0};
      o.yrs.add(y);
      const pv = (r.value_vs_typical == null || r.value_vs_typical === '') ? null : +r.value_vs_typical, fin = (r.pos_finish_rank == null || r.pos_finish_rank === '') ? 999 : +r.pos_finish_rank, tr = +r.team_rank, pos = r.position;
      const auc = r.draft_type === 'Auction', cheap = auc ? +r.price <= 3 : tr >= 8;
      if (pv != null && ['QB', 'RB', 'WR', 'TE'].includes(pos)) { o.v += pv; o.vn++; }
      if (tr === 1) { o.r1 += +r.season_pts || 0; o.r1n++; if (auc) { o.tp += +r.price; o.tpn++; } }
      if (cheap && fin <= 12 && ['QB', 'RB', 'WR', 'TE'].includes(pos)) o.late++;
      if (tr <= 3 && (((pos === 'RB' || pos === 'WR') && fin > 24) || ((pos === 'QB' || pos === 'TE') && fin > 12))) o.bust++;
    }
    const r1 = (x) => Math.round(x * 10) / 10;
    return Object.values(by).map((o) => ({owner: o.owner, drafts: o.yrs.size, avg_value: o.vn ? r1(o.v / o.vn) : null, r1_pts: o.r1n ? r1(o.r1 / o.r1n) : null,
      late_hits: o.late, busts: o.bust, top_price: o.tpn ? r1(o.tp / o.tpn) : null})).sort((a, b) => (b.avg_value ?? -99) - (a.avg_value ?? -99));
  }});""")
rep("""dash.calc('tradeOwners', {inputs: ['tradeSides'], title: 'Trading by owner',
  description: 'Per owner, trades since 2018: total, as buyer (playoff odds 25+ points above the partner at the time), as seller, even or preseason swaps, future keepers received and given up (kept by the receiving team the next season), and seasons where the owner bought and made the playoffs.',
  fn: (sides) => {
    const by = {}, kin = {};
    for (const s of sides) kin[s.trade_id + '|' + s.owner] = +s.future_keepers_received || 0;
    for (const s of sides) {
      const o = by[s.owner] = by[s.owner] || {owner: s.owner, trades: 0, bought: 0, sold: 0, even: 0, keepers_in: 0, keepers_out: 0, bp: new Set()};
      o.trades++;
      if (s.role === 'Buyer') { o.bought++; if (s.made_playoffs === 'Y') o.bp.add(s.season); }
      else if (s.role === 'Seller') o.sold++; else o.even++;
      o.keepers_in += +s.kept_in || 0; o.keepers_out += +s.kept_out || 0;
    }
    return Object.values(by).map((o) => ({owner: o.owner, trades: o.trades, bought: o.bought, sold: o.sold, even: o.even, keepers_in: o.keepers_in,
      keepers_out: o.keepers_out, buy_po: o.bp.size})).sort((a, b) => b.trades - a.trades || b.bought - a.bought);
  }});""",
    """dash.calc('tradeOwners', {inputs: ['tradeSides'], title: 'Trading by owner',
  description: 'Per owner, trades since 2018: total, as buyer (playoff odds 25+ points above the partner at the time), as seller, even or preseason swaps, starter points the players received and given up scored for their new teams the rest of that regular season, and seasons where the owner bought and made the playoffs.',
  fn: (sides) => {
    const by = {}, got = {};
    for (const s of sides) got[s.trade_id + '|' + s.owner] = +s.starter_pts_received_rest_of_season || 0;
    for (const s of sides) {
      const o = by[s.owner] = by[s.owner] || {owner: s.owner, trades: 0, bought: 0, sold: 0, even: 0, pts_in: 0, pts_out: 0, bp: new Set()};
      o.trades++;
      if (s.role === 'Buyer') { o.bought++; if (s.made_playoffs === 'Y') o.bp.add(s.season); }
      else if (s.role === 'Seller') o.sold++; else o.even++;
      o.pts_in += got[s.trade_id + '|' + s.owner];
      for (const p of String(s.partner).split(', ')) o.pts_out += got[s.trade_id + '|' + p] || 0;
    }
    return Object.values(by).map((o) => ({owner: o.owner, trades: o.trades, bought: o.bought, sold: o.sold, even: o.even, pts_in: Math.round(o.pts_in),
      pts_out: Math.round(o.pts_out), buy_po: o.bp.size})).sort((a, b) => b.trades - a.trades || b.bought - a.bought);
  }});""")
# draft board
rep("""const shortName = (n) => { const p = String(n).split(' '); return p.length > 1 && !/D\\/ST/.test(n) ? p[0][0] + '. ' + p.slice(1).join(' ') : n; };
function draftBoard(yr) {
  const el = $('#board'); if (D('draft').status !== 'ok') { el.replaceChildren(); return; }
  const picks = rowsOf('draft').filter((r) => +r.season === yr);
  const order = picks.filter((r) => +r.round === 1).sort((a, b) => a.round_pick - b.round_pick).map((r) => r.owner);
  const rounds = d3.max(picks, (r) => +r.round) || 0;
  const cell = {}; picks.forEach((r) => (cell[r.round + '|' + r.owner] = cell[r.round + '|' + r.owner] || r));""",
    """const shortName = (n) => { const p = String(n).split(' '); return p.length > 1 && !/D\\/ST/.test(n) ? p[0][0] + '. ' + p.slice(1).join(' ') : n; };
const firstName = (n) => String(n).split(' ')[0] + (['Michael', 'Jeremy', 'Jacob', 'Jason', 'Jeff', 'Tracy', 'Mallory', 'Randy'].includes(String(n).split(' ')[0]) ? ' ' + String(n).split(' ')[1][0] + '.' : '');
function draftBoard(yr) {
  const el = $('#board'); if (D('draft').status !== 'ok') { el.replaceChildren(); return; }
  const picks = rowsOf('draft').filter((r) => +r.season === yr);
  const auc = picks.length && picks[0].draft_type === 'Auction';
  const top = (o) => picks.find((r) => r.owner === o && +r.team_rank === 1);
  const order = auc ? [...new Set(picks.map((r) => r.owner))].sort((a, b) => (+top(b).price - +top(a).price) || a.localeCompare(b))
    : picks.filter((r) => +r.round === 1).sort((a, b) => a.round_pick - b.round_pick).map((r) => r.owner);
  const rounds = d3.max(picks, (r) => +r.team_rank) || 0;
  const cell = {}; picks.forEach((r) => (cell[r.team_rank + '|' + r.owner] = cell[r.team_rank + '|' + r.owner] || r));""")
rep("""  hr.appendChild(Object.assign(document.createElement('th'), {className: 'rd', textContent: 'Rd'}));
  order.forEach((o) => hr.appendChild(Object.assign(document.createElement('th'), {textContent: o, className: o === ME ? 'me' : ''})));""",
    """  hr.appendChild(Object.assign(document.createElement('th'), {className: 'rd', textContent: auc ? '#' : 'Rd'}));
  order.forEach((o) => hr.appendChild(Object.assign(document.createElement('th'), {textContent: firstName(o), title: o, className: o === ME ? 'me' : ''})));""")
rep("""        const sp = document.createElement('span'); sp.textContent = r.position + ((r.season_pts != null && r.season_pts !== '') ? ' · ' + Math.round(+r.season_pts) : '');
        td.append(b, sp);
        if (r.keeper === 'Y') td.classList.add('kp');
        if (o === ME) td.classList.add('me');
        if (window.NJdr.keepOnly && r.keeper !== 'Y') td.classList.add('dim');
        const pv = (r.value_vs_typical == null || r.value_vs_typical === '') ? null : +r.value_vs_typical;
        if (pv != null && yr !== 2008) {""",
    """        const sp = document.createElement('span'); sp.textContent = (auc ? '$' + r.price + ' · ' : '') + r.position + ((r.season_pts != null && r.season_pts !== '') ? ' · ' + Math.round(+r.season_pts) : '');
        td.append(b, sp);
        if (o === ME) td.classList.add('me');
        const pv = (r.value_vs_typical == null || r.value_vs_typical === '') ? null : +r.value_vs_typical;
        if (pv != null && r.draft_type !== 'Offline') {""")
rep("""['', 'Pick ' + r.overall + ' (round ' + r.round + ')' + (r.keeper === 'Y' ? ' · keeper' + (r.keeper_year ? ', year ' + r.keeper_year : '') : '')],""",
    """['', auc ? '$' + r.price + ' (his #' + r.team_rank + ' buy; nominated ' + d3.format('d')(+r.overall) + ')' : 'Pick ' + r.overall + ' (round ' + r.round + ')'],""")
rep("""window.NJdr = window.NJdr || {season: null, keepOnly: false};""", """window.NJdr = window.NJdr || {season: null};""")
rep("""$('#dr-keep').addEventListener('change', (e) => { window.NJdr.keepOnly = e.target.checked; draw(); });\n""", '')
rep("""    if (years.length && sel.options.length !== years.length) sel.replaceChildren(...years.map((y) => new Option(y + (y === 2026 ? ' (in progress)' : y === 2008 ? ' (offline draft)' : ''), y)));
    const yr = window.NJdr.season || (years.includes(2025) ? 2025 : years[0]); sel.value = yr; $('#dr-keep').checked = window.NJdr.keepOnly;""",
    """    const dtype = (y) => (all.find((r) => +r.season === y) || {}).draft_type;
    if (years.length && sel.options.length !== years.length) sel.replaceChildren(...years.map((y) => new Option(y + (y === 2026 ? ' (in progress)' : '') + ' · ' + String(dtype(y)).toLowerCase(), y)));
    const yr = window.NJdr.season || (years.includes(2025) ? 2025 : years[0]); sel.value = yr;""")
rep("""    const nk = all.filter((r) => +r.season === yr && r.keeper === 'Y').length;
    $('#board-title').textContent = yr + ' draft board' + (nk ? ' · ' + nk + ' keepers' : '');
    $('#board-note').textContent = yr === 2008
      ? '2008 was an offline draft that was entered into ESPN by position, so this is not the real pick order and no shading is shown.'
      : 'Each column is a team in first-round order (snake draft). Outlined = keeper. Shading compares where the player finished at his position with how players taken at that spot typically finish (e.g. the 5th RB drafted usually finishes around RB10): green beat it, red fell short. Points are full-season fantasy points.' +
        (yr === 2026 ? ' 2026 points and shading are season to date.' : yr <= 2009 ? ' Keepers started in 2010.' : '');""",
    """    const dt = dtype(yr);
    $('#board-title').textContent = yr + (dt === 'Auction' ? ' auction' : ' draft board');
    $('#board-note').textContent = (dt === 'Offline'
      ? yr + ' was an offline draft that was entered into ESPN afterwards, so this is not the real pick order and no shading is shown.'
      : dt === 'Auction'
        ? 'Each column is a team, biggest spender on a single player first, with its roster in order of price. Shading compares where the player finished at his position with how players at that price rank typically finish (the most expensive RB is "RB1", and RB1s usually finish around RB15): green beat it, red fell short. Points are full-season fantasy points.'
        : 'Each column is a team in first-round order (snake draft). Shading compares where the player finished at his position with how players taken at that spot typically finish (e.g. the 5th RB drafted usually finishes around RB15): green beat it, red fell short. Points are full-season fantasy points.') +
      (yr === 2026 ? ' 2026 points and shading are season to date.' : '');""")
rep("""    const done = all.filter((r) => +r.season >= 2009 && +r.season <= 2025 && keepO(r.owner));
    const k = (r) => r.season + ',' + r.overall, me = (r) => (r.owner === ME ? 'me' : '');
    rowsTo($('#steals-table'), done.filter((r) => r.keeper !== 'Y' && (r.value_vs_typical != null && r.value_vs_typical !== '')).sort((a, b) => b.value_vs_typical - a.value_vs_typical).slice(0, 10),
      (r, i) => [[i + 1, 'n'], [r.owner], [r.season], [r.player + ' (' + r.position + ')'], [r.round, 'n'], [r.position + r.pos_drafted_rank + ' → ' + r.position + r.pos_finish_rank, 'n']], k, me);
    rowsTo($('#busts-table'), done.filter((r) => +r.round === 1 && r.keeper !== 'Y').sort((a, b) => a.season_pts - b.season_pts).slice(0, 10),
      (r, i) => [[i + 1, 'n'], [r.owner], [r.season], [r.player + ' (' + r.position + ')'], [r.overall, 'n'], [num(r.season_pts, 1), 'n']], k, me);
    rowsTo($('#bestkeep-table'), done.filter((r) => r.keeper === 'Y' && (r.value_vs_typical != null && r.value_vs_typical !== '')).sort((a, b) => b.value_vs_typical - a.value_vs_typical).slice(0, 10),
      (r, i) => [[i + 1, 'n'], [r.owner], [r.season], [r.player + ' (' + r.position + ')'], [r.round, 'n'], [r.position + r.pos_finish_rank, 'n']], k, me);
    rowsTo($('#worstkeep-table'), done.filter((r) => r.keeper === 'Y').sort((a, b) => a.season_pts - b.season_pts || a.round - b.round).slice(0, 10),
      (r, i) => [[i + 1, 'n'], [r.owner], [r.season], [r.player + ' (' + r.position + ')'], [r.round, 'n'], [num(r.season_pts, 1), 'n']], k, me);
    fillTable($('#draftowner-table'), rowsOf('draftOwners').filter((r) => keepO(r.owner)), [{f: 'owner'}, {f: 'drafts', cls: 'n'}, {f: 'avg_value', cls: 'n', fmt: sgn}, {f: 'r1_pts', cls: 'n wide', fmt: (v) => num(v, 1)},
      {f: 'late_hits', cls: 'n'}, {f: 'busts', cls: 'n'}, {f: 'keepers', cls: 'n'}, {f: 'keeper_value', cls: 'n', fmt: sgn}, {f: 'keeper_duds', cls: 'n wide'}], (r) => encodeURIComponent(r.owner), me);""",
    """    const done = all.filter((r) => +r.season >= 2005 && +r.season <= 2025 && r.draft_type !== 'Offline' && keepO(r.owner));
    const k = (r) => r.season + ',' + r.overall, me = (r) => (r.owner === ME ? 'me' : '');
    const cost = (r) => (r.draft_type === 'Auction' ? '$' + r.price : 'Rd ' + r.round);
    const has = (v) => v != null && v !== '';
    rowsTo($('#steals-table'), done.filter((r) => has(r.value_vs_typical)).sort((a, b) => b.value_vs_typical - a.value_vs_typical).slice(0, 10),
      (r, i) => [[i + 1, 'n'], [r.owner], [r.season], [r.player + ' (' + r.position + ')'], [cost(r), 'n'], [r.position + r.pos_drafted_rank + ' → ' + r.position + r.pos_finish_rank, 'n']], k, me);
    rowsTo($('#busts-table'), done.filter((r) => +r.team_rank === 1).sort((a, b) => (+a.season_pts || 0) - (+b.season_pts || 0)).slice(0, 10),
      (r, i) => [[i + 1, 'n'], [r.owner], [r.season], [r.player + ' (' + r.position + ')'], [cost(r), 'n'], [num(r.season_pts || 0, 1), 'n']], k, me);
    rowsTo($('#bestkeep-table'), done.filter((r) => r.draft_type === 'Auction' && +r.price <= 3 && has(r.season_pts)).sort((a, b) => b.season_pts - a.season_pts).slice(0, 10),
      (r, i) => [[i + 1, 'n'], [r.owner], [r.season], [r.player + ' (' + r.position + ')'], ['$' + r.price, 'n'], [num(r.season_pts, 1), 'n']], k, me);
    rowsTo($('#worstkeep-table'), done.filter((r) => r.draft_type === 'Auction' && +r.price >= 40).sort((a, b) => (+a.season_pts || 0) - (+b.season_pts || 0) || b.price - a.price).slice(0, 10),
      (r, i) => [[i + 1, 'n'], [r.owner], [r.season], [r.player + ' (' + r.position + ')'], ['$' + r.price, 'n'], [num(r.season_pts || 0, 1), 'n']], k, me);
    fillTable($('#draftowner-table'), rowsOf('draftOwners').filter((r) => keepO(r.owner)), [{f: 'owner'}, {f: 'drafts', cls: 'n'}, {f: 'avg_value', cls: 'n', fmt: sgn}, {f: 'r1_pts', cls: 'n wide', fmt: (v) => num(v, 1)},
      {f: 'late_hits', cls: 'n'}, {f: 'busts', cls: 'n'}, {f: 'top_price', cls: 'n wide', fmt: (v) => (v == null ? '—' : '$' + num(v, 1))}], (r) => encodeURIComponent(r.owner), me);""")
rep("""    const got = (s) => String(s.received || '').replace(/ \\*likely kept\\*/g, ' ☆').replace(/ \\*kept\\*/g, ' ★').split('; ').join(', ');""",
    """    const got = (s) => String(s.received || '').split('; ').join(', ');""")
rep("""    const kIn = done2.reduce((a, s) => a + (+s.kept_in || 0), 0), kSell = done2.filter((s) => s.role === 'Seller').reduce((a, s) => a + (+s.kept_in || 0), 0);
    $('#tt-k').textContent = kIn; $('#tt-k-sub').textContent = kSell + ' landed with sellers (2018–2024 trades)';""",
    """    const tc = d3.rollups(done2, (v) => v.length, (s) => s.owner).sort((a, b) => b[1] - a[1]);
    $('#tt-k').textContent = tc.length ? tc[0][1] : '—'; $('#tt-k-sub').textContent = tc.length ? tc.filter((x) => x[1] === tc[0][1]).map((x) => x[0]).join(', ') + ', 2018–2025' : '—';""")
# game log
rep('Every game ESPN recorded, 2008 to 2026 Week 13.', 'Every game ESPN recorded, 2004 to 2026 Week 13.')

out = src
for a, b, n in E:
    c = out.count(a)
    if c != n: sys.exit('expected %d of: %s (found %d)' % (n, a[:90], c))
    out = out.replace(a, b)
open(sys.argv[2], 'w').write(out)
print('ok', len(E), 'edits')

// ESPN pull for the Narberth Jewish League (ESPN league 7374), any seasons.
// Run in the Claude browser pane on a fantasy.espn.com tab while signed in (javascript_tool):
//   1) paste this file with YEARS and LAST set. It starts the pull in the background and returns at once.
//      YEARS: seasons to pull (weekly update: [2026]; full rebuild: 2004..2026).
//      LAST: last COMPLETED week of the season in progress (ignored for finished seasons).
//   2) poll  window.__NJlog  until it says "all done".
//   3) the pull is gzipped + base64'd into window.__NJb64 (the log gives its length). Fetch it in 200,000-character pieces:
//        'B64|0|' + window.__NJb64.slice(0, 200000) + '|END'      then |1| with slice(200000, 400000), and so on
//      Each answer is too big to show, so the tool saves it to a file. Then:
//        python3 extract.py <saved file> [<saved file> ...]      (writes data/espn<Y>.json for every season in the pull)
// Seasons before 2018 come from ESPN's leagueHistory endpoint (starters only, no bench/transactions).
const L = 7374, YEARS = [2026], LAST = 13, CUR = 2026;   // full rebuild: YEARS = Array.from({length: 23}, (_, i) => 2004 + i)
const B = 'https://lm-api-reads.fantasy.espn.com/apis/v3/games/ffl';
const get = async (u, h = {}) => { for (let k = 0; k < 4; k++) { try { const r = await fetch(u, {credentials: 'include', headers: h}); if (r.ok) { const j = await r.json(); return Array.isArray(j) ? j[0] : j; } } catch (e) {} await new Promise((r) => setTimeout(r, 1200)); } return null; };
const url = (y, v) => y < 2018 ? `${B}/leagueHistory/${L}?seasonId=${y}&${v}` : `${B}/seasons/${y}/segments/0/leagues/${L}?${v}`;
window.__NJ = {}; window.__NJlog = [];
(async () => {
  for (const y of YEARS) { try {
    const R = {season: y, league: L, draft: [], box: [], tot: [], players: {}, pts: {}, teams: [], tx: [], pt: {}, sch: {}, members: [], schedule: [], meta: {}};
    const base = await get(url(y, 'view=mDraftDetail&view=mTeam&view=mSettings&view=mStatus&view=mMatchupScore'));
    const ss = base.settings.scheduleSettings;
    R.meta = {draftType: base.settings.draftSettings.type, auctionBudget: base.settings.draftSettings.auctionBudget, regWeeks: ss.matchupPeriodCount,
      playoffTeams: ss.playoffTeamCount, seeding: ss.playoffSeedingRule, reseed: ss.playoffReseed, size: base.settings.size, final: base.status.finalScoringPeriod};
    const last = y === CUR ? LAST : base.status.finalScoringPeriod; R.last = last;
    R.members = (base.members || []).map((m) => [m.id, m.firstName, m.lastName]);
    R.teams = base.teams.map((t) => [t.id, t.abbrev, ((t.location || '') + ' ' + (t.nickname || '')).trim() || (t.name || '').trim(), (t.owners || [])[0], t.playoffSeed,
      t.record.overall.wins, t.record.overall.losses, t.record.overall.ties, t.record.overall.pointsFor, t.record.overall.pointsAgainst,
      t.transactionCounter?.acquisitions, t.transactionCounter?.trades, t.rankCalculatedFinal]);
    R.schedule = base.schedule.map((g) => [g.matchupPeriodId, g.home?.teamId, g.home?.totalPoints, g.away?.teamId, g.away?.totalPoints, g.winner, g.playoffTierType]);
    R.draft = (base.draftDetail?.picks || []).map((p) => [p.overallPickNumber, p.roundId, p.roundPickNumber, p.teamId, p.playerId, p.keeper ? 1 : 0, p.bidAmount || 0, p.nominatingTeamId || 0]);
    for (let w = 1; w <= last; w++) {
      const j = await get(url(y, `view=mBoxscore&view=mMatchupScore&scoringPeriodId=${w}`));
      for (const g of j?.schedule || []) for (const side of [g.home, g.away]) {
        if (!side) continue;
        const pts = side.pointsByScoringPeriod || {}; if (!(String(w) in pts)) continue;
        R.tot.push([w, g.matchupPeriodId, side.teamId, pts[w]]);
        const ros = side.rosterForCurrentScoringPeriod || side.rosterForMatchupPeriod; if (!ros) continue;
        for (const e of ros.entries || []) {
          const pe = e.playerPoolEntry || {}, pl = pe.player || {};
          if (pl.id != null) { if (!R.players[pl.id]) R.players[pl.id] = [pl.fullName, pl.defaultPositionId, pl.proTeamId]; R.pt[w + '|' + pl.id] = pl.proTeamId; }
          R.box.push([w, side.teamId, e.playerId, e.lineupSlotId, Math.round((pe.appliedStatTotal ?? 0) * 100) / 100]);
        }
      }
    }
    const dd = (a) => { const s = new Set(); return a.filter((r) => { const k = r.join('|'); if (s.has(k)) return false; s.add(k); return true; }); };
    R.box = dd(R.box); R.tot = dd(R.tot);
    const ids = [...new Set([...R.draft.map((d) => d[4]), ...R.box.map((b) => b[2])])];
    for (let i = 0; i < ids.length; i += 150) {
      const j = await get(url(y, 'view=kona_player_info'), {'x-fantasy-filter': JSON.stringify({players: {filterIds: {value: ids.slice(i, i + 150)}}})});
      for (const p of j?.players || []) {
        const pl = p.player; if (!R.players[pl.id]) R.players[pl.id] = [pl.fullName, pl.defaultPositionId, pl.proTeamId];
        const st = (pl.stats || []).find((s) => s.seasonId === y && s.scoringPeriodId === 0 && s.statSourceId === 0 && s.statSplitTypeId === 0);
        if (st) R.pts[pl.id] = Math.round((st.appliedTotal ?? 0) * 100) / 100;
      }
    }
    if (y >= 2018) {
      for (let w = 0; w <= Math.min(last + 1, R.meta.final); w++) {
        const j = await get(url(y, `view=mTransactions2&scoringPeriodId=${w}`));
        for (const t of j?.transactions || []) if (t.status === 'EXECUTED')
          R.tx.push([t.id, w, t.type, t.teamId, t.proposedDate || null, t.processDate || null, (t.items || []).map((i) => [i.type, i.playerId, i.fromTeamId, i.toTeamId]), t.relatedTransactionId || null]);
      }
      const s2 = new Set(); R.tx = R.tx.filter((t) => { if (s2.has(t[0])) return false; s2.add(t[0]); return true; });
      const sc = await get(`${B}/seasons/${y}?view=proTeamSchedules_wl`);
      for (const t of sc?.settings?.proTeams || []) for (const [sp, arr] of Object.entries(t.proGamesByScoringPeriod || {})) for (const x of arr) R.sch[sp + '|' + t.id] = x.date;
    }
    window.__NJ[y] = R;
    window.__NJlog.push(y + ': ' + R.meta.draftType + ' box ' + R.box.length + ' tot ' + R.tot.length + ' draft ' + R.draft.length + ' pts ' + Object.keys(R.pts).length + ' tx ' + R.tx.length);
  } catch (e) { window.__NJlog.push(y + ' ERROR ' + e); } }
  const cs = new Blob([JSON.stringify(window.__NJ)]).stream().pipeThrough(new CompressionStream('gzip'));
  const buf = new Uint8Array(await new Response(cs).arrayBuffer());
  let bin = ''; for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  window.__NJb64 = btoa(bin);
  window.__NJlog.push('all done; __NJb64 length ' + window.__NJb64.length);
})();
'started ' + YEARS.join(',');

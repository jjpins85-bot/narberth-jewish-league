"""Build every NJL dataset from the ESPN pulls (data/espn<Y>.json) plus the season/game history (data/games.csv, data/seasons.csv).
usage: python3 build.py 2026 13        (season in progress, last completed week)
Season in progress: games and seasons rows are rebuilt from ESPN; finished seasons keep their rows.
Writes data/: games, seasons, team_weeks, lineups<Y>, draft, trades, schedule_<Y>.json, player_seasons (for traits.py).
Then run odds.py (odds, leverage, tradeSides roles) and traits.py."""
import json, csv, io, os, sys, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
Y = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
LAST = int(sys.argv[2]) if len(sys.argv) > 2 else None
POS = {1: 'QB', 2: 'RB', 3: 'WR', 4: 'TE', 5: 'K', 16: 'D/ST'}
SLOT = {0: 'QB', 2: 'RB', 3: 'RB/WR', 4: 'WR', 6: 'TE', 16: 'D/ST', 17: 'K', 20: 'Bench', 21: 'IR', 23: 'FLEX'}
NEED = {'QB': 1, 'RB': 2, 'WR': 2, 'TE': 1, 'D/ST': 1, 'K': 1}   # plus one RB/WR/TE flex
FULL_ROSTER_FROM = 2018                                          # bench and IR recorded from 2018

def rd(fn): return list(csv.DictReader(open('data/%s.csv' % fn, encoding='utf-8')))
def wr(fn, rows, cols=None):
    cols = cols or list(rows[0].keys())
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=cols, lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    open('data/%s.csv' % fn, 'w', encoding='utf-8').write(b.getvalue()); print('wrote', fn, len(rows))

RAW = {}
for fn in sorted(glob.glob('data/espn[0-9][0-9][0-9][0-9].json')):
    Rj = json.load(open(fn))
    if 'members' in Rj:       # keep owner names only: drop ESPN member ids so the pulls are safe to commit
        mem = {m[0]: (m[1] + ' ' + m[2]).strip().title() for m in Rj['members']}
        Rj['owners'] = {str(t[0]): mem.get(t[3], 'Team %d' % t[0]) for t in Rj['teams']}
        del Rj['members']
        for t in Rj['teams']: t[3] = None
        json.dump(Rj, open(fn, 'w'))
    RAW[int(os.path.basename(fn)[4:8])] = Rj
games_old, seasons_old = rd('games'), rd('seasons')
gcols, scols = list(games_old[0].keys()), list(seasons_old[0].keys())
for c in ('teams', 'playoff_teams'):
    if c not in scols: scols.append(c)

# ---------- season in progress: games + seasons from ESPN ----------
R = RAW[Y]
if LAST is None: LAST = R.get('last')
OWN_CUR = {t[0]: R['owners'][str(t[0])] for t in R['teams']}
TEAM_CUR = {t[0]: t[2] for t in R['teams']}
new = []
for wk in range(1, LAST + 1):
    n = 0
    for w, h, hp, a, ap, win, tier in R['schedule']:
        if w != wk or tier != 'NONE' or a is None: continue
        n += 1
        W, L_, Wp, Lp = (h, a, hp, ap) if win in ('HOME', 'TIE') else (a, h, ap, hp)
        new.append({'game_id': '%d-%02d-%d' % (Y, wk, n), 'season': Y, 'week': wk, 'category': 'Regular Season', 'game_type': 'Regular Season',
                    'winner': OWN_CUR[W], 'winner_team': TEAM_CUR[W], 'winner_pts': round(Wp, 2), 'loser': OWN_CUR[L_], 'loser_team': TEAM_CUR[L_],
                    'loser_pts': round(Lp, 2), 'margin': round(Wp - Lp, 2), 'tie': 'Y' if win == 'TIE' else 'N'})
games = [g for g in games_old if int(g['season']) != Y] + new
wr('games', games, gcols)
# standings from the games themselves (ESPN's record/seed can include the week in progress)
rec = collections.defaultdict(lambda: [0, 0, 0, 0.0, 0.0])
for g in new:
    a, b = rec[g['winner']], rec[g['loser']]
    a[3] += g['winner_pts']; a[4] += g['loser_pts']; b[3] += g['loser_pts']; b[4] += g['winner_pts']
    if g['tie'] == 'Y': a[2] += 1; b[2] += 1
    else: a[0] += 1; b[1] += 1
order = sorted(OWN_CUR.values(), key=lambda o: (-(rec[o][0] + rec[o][2] / 2), -rec[o][3]))
seed_of = {o: i + 1 for i, o in enumerate(order)}
meta = {y: RAW[y]['meta'] for y in RAW}
seasons = []
for s in seasons_old:
    if int(s['season']) == Y: continue
    m = meta.get(int(s['season']), {})
    s['teams'] = s.get('teams') or m.get('size', 10); s['playoff_teams'] = s.get('playoff_teams') or m.get('playoffTeams', 6)
    seasons.append(s)
for t in R['teams']:
    o = OWN_CUR[t[0]]; w, l, ti, pf, pa = rec[o]
    seasons.append({'season': Y, 'owner': o, 'team': t[2], 'franchise': t[0], 'seed': seed_of[o], 'final_rank': '', 'w': w, 'l': l, 't': ti,
                    'pf': round(pf, 2), 'pa': round(pa, 2), 'status': 'In progress', 'acquisitions': t[10], 'trades': t[11],
                    'teams': meta[Y]['size'], 'playoff_teams': meta[Y]['playoffTeams']})
seasons.sort(key=lambda s: (int(s['season']), int(s['seed'])))
wr('seasons', seasons, scols)
fut = [[w, OWN_CUR[h], OWN_CUR[a]] for w, h, hp, a, ap, win, tier in R['schedule'] if tier == 'NONE' and w > LAST and a is not None]
json.dump({'last_done': LAST, 'future': fut}, open('data/schedule_%d.json' % Y, 'w'))

# ---------- owner of each franchise each season ----------
OWN = {(int(s['season']), int(s['franchise'])): s['owner'] for s in seasons}
def owner(y, t): return OWN.get((y, t), 'Team %s' % t)

# ---------- per season: lineups, team weeks, draft, transactions ----------
tweeks, draft, trades, adds, pseason, lu_cur = [], [], [], [], [], []
hist = collections.defaultdict(list)          # (position, pos_drafted_rank) -> finishes, all non-offline seasons
per_year_picks = {}
for y in sorted(RAW):
    R = RAW[y]; m = R['meta']
    last = LAST if y == Y else R['last']
    players = {int(k): (v[0], POS.get(v[1], str(v[1]))) for k, v in R['players'].items()}
    pname = lambda p: players.get(p, ('Unknown player %d' % p, ''))[0]
    ppos = lambda p: players.get(p, ('', ''))[1]
    full = y >= FULL_ROSTER_FROM
    reg = m['regWeeks']
    box = [b for b in R['box'] if b[0] <= last]
    # late adds (picked up after the player's game kicked off) can't count toward the best possible lineup
    late = set()
    for tid, w, typ, team, pdt, xdt, items, rel in R['tx']:
        if typ not in ('WAIVER', 'FREEAGENT'): continue
        when = xdt or pdt
        for it, p, frm, to in items:
            if it != 'ADD' or not when: continue
            kick = R['sch'].get('%d|%s' % (w, R['pt'].get('%d|%d' % (w, p))))
            if kick and when > kick: late.add((w, to, p))
    started = collections.defaultdict(lambda: [0, 0.0]); rostered = collections.defaultdict(set); tw = collections.defaultdict(list)
    for w, t, p, slot, pt in box:
        st = slot not in (20, 21)
        if y == Y:
            lu_cur.append({'season': y, 'week': w, 'owner': owner(y, t), 'player': pname(p), 'position': ppos(p), 'slot': SLOT.get(slot, str(slot)),
                           'starter': 'Y' if st else 'N', 'points': pt})
        rostered[(t, p)].add(w)
        if st: started[(t, p)][0] += 1; started[(t, p)][1] += pt
        tw[(w, t)].append((p, slot, pt))
        k = (y, owner(y, t), p)
    for w, mp, t, score in sorted(R['tot']):
        if w > last: continue
        ent = tw[(w, t)]; starters = [e for e in ent if e[1] not in (20, 21)]
        sp = round(sum(e[2] for e in starters), 2)
        row = {'season': y, 'week': w, 'week_type': 'Regular Season' if w <= reg else 'Postseason', 'owner': owner(y, t), 'score': score,
               'bench_pts': '', 'optimal_pts': '', 'pts_left_on_bench': '', 'efficiency': '', 'zero_pt_starters': '',
               'lineup_complete': 'Y' if abs(sp - score) < 0.05 else 'N'}
        if full:
            avail = [e for e in ent if e[1] != 21 and (w, t, e[0]) not in late]
            bypos = collections.defaultdict(list)
            for p, slot, pt in avail: bypos[ppos(p)].append(pt)
            for k2 in bypos: bypos[k2].sort(reverse=True)
            opt, flex = 0, []
            for pos, n in NEED.items():
                opt += sum(bypos[pos][:n])
                if pos in ('RB', 'WR', 'TE'): flex += bypos[pos][n:]
            opt += max(flex) if flex else 0
            row.update(bench_pts=round(sum(e[2] for e in ent if e[1] == 20), 2), optimal_pts=round(opt, 2), pts_left_on_bench=round(max(0, opt - score), 2),
                       efficiency=round(score / opt, 4) if opt else '', zero_pt_starters=sum(1 for e in starters if e[2] <= 0))
        tweeks.append(row)
    complete_frac = sum(1 for r in tweeks if r['season'] == y and r['lineup_complete'] == 'Y') / max(1, sum(1 for r in tweeks if r['season'] == y))
    # player-team seasons (starter points by how the player was acquired), for the waiver-wire skill
    drafted_by = {(R2[3], R2[4]) for R2 in R['draft']}
    any_drafted = {d[4] for d in R['draft']}
    for (t, p), (n, pts_) in started.items():
        pseason.append({'season': y, 'owner': owner(y, t), 'player': pname(p), 'position': ppos(p),
                        'acquired': 'Drafted' if (t, p) in drafted_by else ('Drafted by another team' if p in any_drafted else 'Undrafted'),
                        'starts': n, 'starter_pts': round(pts_, 2), 'lineups_complete': round(complete_frac, 3)})
    # draft: position rank by pick order (snake) or by price (auction)
    pts = {int(k): v for k, v in R['pts'].items()}
    posrank = {}
    for pos in set(POS.values()):
        for i, p in enumerate(sorted([p for p in pts if ppos(p) == pos], key=lambda p: -pts[p])): posrank[p] = i + 1
    auction = m['draftType'] == 'AUCTION'
    picks = sorted([d for d in R['draft'] if d[4]], key=(lambda d: (-d[6], d[0])) if auction else (lambda d: d[0]))
    taken = collections.Counter(); rows = []
    for ov, rnd, rp, t, p, kp, bid, nom in picks:
        taken[ppos(p)] += 1
        s = started.get((t, p), [0, 0.0])
        rows.append({'season': y, 'draft_type': m['draftType'].title(), 'overall': ov, 'round': rnd, 'round_pick': rp, 'price': bid if auction else '',
                     'team_rank': '', 'owner': owner(y, t), 'player': pname(p), 'position': ppos(p), 'pos_drafted_rank': taken[ppos(p)],
                     'season_pts': pts.get(p, ''), 'pos_finish_rank': posrank.get(p, ''), 'expected_finish': '', 'value_vs_typical': '',
                     'starts_for_drafter': s[0], 'starter_pts_for_drafter': round(s[1], 2)})
    # each team's own pick order: the round (snake), or how its money was spent, most expensive first (auction)
    tr_ = collections.defaultdict(list)
    for r in rows: tr_[r['owner']].append(r)
    for o, lst in tr_.items():
        for i, r in enumerate(sorted(lst, key=(lambda r: (-r['price'], r['overall'])) if auction else (lambda r: r['overall']))): r['team_rank'] = i + 1
    per_year_picks[y] = rows
    if m['draftType'] != 'OFFLINE' and y < Y:
        for r in rows:
            if r['pos_finish_rank'] != '': hist[(r['position'], r['pos_drafted_rank'], y)].append(r['pos_finish_rank'])
    # trades (2018 on): ESPN's log plus players jumping straight from one roster to another between weeks
    if full:
        byid = {t[0]: t for t in R['tx']}; found = {}
        for t in R['tx']:
            if t[2] in ('TRADE_ACCEPT', 'TRADE_UPHOLD'):
                for c in [t] + ([byid[t[7]]] if t[7] in byid else []):
                    its = [i for i in c[6] if i[0] == 'TRADE']
                    if its: found[frozenset(i[1] for i in its)] = (t[1], its); break
        ros = collections.defaultdict(dict)
        for w, t, p, slot, pt in box: ros[w][p] = t
        addw = collections.defaultdict(set)
        for t in R['tx']:
            if t[2] in ('WAIVER', 'FREEAGENT', 'ROSTER'):
                for it, p, frm, to in t[6]:
                    if it == 'ADD': addw[(p, to)].add(t[1])
        weeks = sorted(ros); jumps = collections.defaultdict(list)
        for a_, b_ in zip(weeks, weeks[1:]):
            for p, t in ros[a_].items():
                t2 = ros[b_].get(p)
                if t2 and t2 != t and not any(a_ <= w <= b_ + 1 for w in addw[(p, t2)]):
                    jumps[(b_, frozenset((t, t2)))].append(['TRADE', p, t, t2])
        for (w, pair), its in jumps.items():
            ids = frozenset(i[1] for i in its)
            if not any(ids & k for k in found): found[ids] = (w, its)
        for n, (k, (w, its)) in enumerate(sorted(found.items(), key=lambda kv: kv[1][0])):
            tid = '%d-T%d' % (y, n + 1)
            for _, p, frm, to in its:
                if frm is None or to is None or frm < 0 or to < 0: continue
                trades.append({'season': y, 'week': max(w, 0), 'trade_id': tid, 'player': pname(p), 'position': ppos(p), 'from_owner': owner(y, frm), 'to_owner': owner(y, to),
                               'season_pts': pts.get(p, ''), 'starter_pts_after': round(sum(b[4] for b in box if b[2] == p and b[1] == to and b[0] >= w and b[3] not in (20, 21) and b[0] <= reg), 2)})

# expected finish for each pick: average finish of picks with the same position rank (+/- 2) in OTHER seasons
for y, rows in per_year_picks.items():
    if RAW[y]['meta']['draftType'] == 'OFFLINE': draft += rows; continue
    for r in rows:
        k = r['pos_drafted_rank']
        v = [f for (pos, dr, yy), fs in hist.items() if pos == r['position'] and abs(dr - k) <= 2 and yy != y for f in fs]
        if v:
            r['expected_finish'] = round(sum(v) / len(v), 1)
            if r['pos_finish_rank'] != '': r['value_vs_typical'] = round(r['expected_finish'] - r['pos_finish_rank'], 1)
    draft += rows

wr('team_weeks', tweeks)
wr('lineups%d' % Y, lu_cur, ['season', 'week', 'owner', 'player', 'position', 'slot', 'starter', 'points'])
wr('draft', draft)
wr('trades', trades)
wr('player_seasons', pseason)
cur = sorted([s for s in seasons if int(s['season']) == Y], key=lambda s: int(s['seed']))
for s in cur: print(s['seed'], s['owner'], s['w'], s['l'], s['t'], s['pf'])
print('remaining games', fut)

"""Playoff odds after every week, game leverage, next week's games, and the buyer/seller side of every trade.
Model: each team's weekly score ~ Normal(mean, sd). Mean = its points per game so far, pulled toward the league
average as if it had played 3 extra league-average games; sd = spread of all scores in the previous five seasons plus this one.
Seeding: wins (ties half), then total points (the league's tiebreaker since 2007; 2004-06 used head-to-head, approximated by points).
usage: python3 odds.py 2026          season in progress only (reads data/schedule_2026.json from build.py)
       python3 odds.py all 2026      every season (finished seasons use their real schedule; 20,000 runs each)
writes: data/odds.csv (all seasons, playoff odds), data/odds<Y>.csv, data/upcoming<Y>.csv, data/leverage.csv, data/tradeSides.csv"""
import sys, os, csv, json, io, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, 'data')
ALL = sys.argv[1] == 'all'
Y = int(sys.argv[2] if ALL else sys.argv[1])
PRIOR, PT = 3, 6
rd = lambda f: list(csv.DictReader(open(os.path.join(DATA, f + '.csv'), encoding='utf-8')))
def wr(f, rows, cols):
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=cols, lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    open(os.path.join(DATA, f + '.csv'), 'w', encoding='utf-8').write(b.getvalue()); print('wrote', f, len(rows))
GAMES = [g for g in rd('games') if g['category'] == 'Regular Season']
SEAS = rd('seasons')

def season_odds(y, N):
    rng = np.random.default_rng(y)
    teams = sorted(s['owner'] for s in SEAS if int(s['season']) == y); T = len(teams); ix = {o: i for i, o in enumerate(teams)}
    played = [g for g in GAMES if int(g['season']) == y]
    sched = collections.defaultdict(list)
    for g in played: sched[int(g['week'])].append((ix[g['winner']], ix[g['loser']], float(g['winner_pts']), float(g['loser_pts']), g['tie'] == 'Y'))
    future = collections.defaultdict(list)
    if y == Y:
        for w, a, b in json.load(open(os.path.join(DATA, 'schedule_%d.json' % y)))['future']: future[w].append((ix[a], ix[b]))
    done = sorted(sched); allw = done + sorted(future)
    recent = [float(g[k]) for g in GAMES if y - 5 <= int(g['season']) < y for k in ('winner_pts', 'loser_pts')]
    now = [float(g[k]) for g in played for k in ('winner_pts', 'loser_pts')]
    base = recent or now
    sd = float(np.std(base + now)); lg0 = float(np.mean(base))
    def simulate(wi):
        wins = np.zeros(T); pf = np.zeros(T); cnt = np.zeros(T)
        for w in done[:wi]:
            for a, b, pa, pb, tie in sched[w]:
                pf[a] += pa; pf[b] += pb; cnt[a] += 1; cnt[b] += 1
                if tie: wins[a] += .5; wins[b] += .5
                else: wins[a] += 1
        lg = lg0 if wi == 0 else pf.sum() / cnt.sum()
        mu = (pf + PRIOR * lg) / (cnt + PRIOR)
        Wn = np.tile(wins, (N, 1)); Pn = np.tile(pf, (N, 1)); first = {}
        for k, w in enumerate(allw[wi:]):
            sc = rng.normal(mu, sd, size=(N, T))
            gl = [(a, b) for a, b, *_ in sched[w]] if w in sched else future[w]
            for gi, (a, b) in enumerate(gl):
                aw = sc[:, a] > sc[:, b]
                Wn[:, a] += aw; Wn[:, b] += ~aw; Pn[:, a] += sc[:, a]; Pn[:, b] += sc[:, b]
                if k == 0: first[gi] = (a, b, aw)
        order = np.argsort(-(Wn * 1e6 + Pn), axis=1)
        seed = np.empty_like(order); np.put_along_axis(seed, order, np.arange(1, T + 1)[None, :].repeat(N, 0), axis=1)
        return Wn, seed, first
    odds, lev, upcoming = [], [], []
    for wi in range(len(done) + 1):
        if wi == len(allw): break
        Wn, seed, first = simulate(wi)
        made = seed <= PT
        for o in teams:
            i = ix[o]
            odds.append({'season': y, 'week': wi, 'owner': o, 'p_playoffs': round(float(made[:, i].mean()), 3), 'p_bye': round(float((seed[:, i] <= 2).mean()), 3),
                         'p_last': round(float((seed[:, i] == T).mean()), 3), 'proj_wins': round(float(Wn[:, i].mean()), 2)})
        gl = sched[allw[wi]] if wi < len(done) else [(a, b, None, None, False) for a, b in future[allw[wi]]]
        for gi, g in enumerate(gl):
            a, b, aw = first[gi]
            pa_w, pa_l, pb_w, pb_l = made[aw, a].mean(), made[~aw, a].mean(), made[~aw, b].mean(), made[aw, b].mean()
            r = {'a_before': round(float(made[:, a].mean()), 3), 'b_before': round(float(made[:, b].mean()), 3), 'a_if_win': round(float(pa_w), 3),
                 'a_if_loss': round(float(pa_l), 3), 'b_if_win': round(float(pb_w), 3), 'b_if_loss': round(float(pb_l), 3), 'leverage': round(float(pa_w - pa_l + pb_w - pb_l), 3)}
            if wi < len(done):
                lev.append({'season': y, 'week': allw[wi], 'winner': teams[a], 'loser': teams[b], 'wpts': g[2], 'lpts': g[3], 'w_before': r['a_before'],
                            'l_before': r['b_before'], 'w_if_win': r['a_if_win'], 'w_if_loss': r['a_if_loss'], 'l_if_win': r['b_if_win'], 'l_if_loss': r['b_if_loss'], 'leverage': r['leverage']})
            else:
                upcoming.append({'week': allw[wi], 'team_a': teams[a], 'team_b': teams[b], **r})
    return odds, lev, upcoming

years = sorted({int(s['season']) for s in SEAS}) if ALL else [Y]
o_new, l_new = [], []
for y in years:
    o, l, up = season_odds(y, 40000 if y == Y else 20000)
    o_new += o; l_new += l
    if y == Y:
        wr('odds%d' % Y, o, ['season', 'week', 'owner', 'p_playoffs', 'p_bye', 'p_last', 'proj_wins'])
        wr('upcoming%d' % Y, up, ['week', 'team_a', 'team_b', 'a_before', 'b_before', 'a_if_win', 'a_if_loss', 'b_if_win', 'b_if_loss', 'leverage'])
        cur = [r for r in o if r['week'] == max(x['week'] for x in o)]
        for r in sorted(cur, key=lambda r: -r['p_playoffs']): print(r['owner'], r['p_playoffs'], r['p_bye'], r['p_last'])
        for u in sorted(up, key=lambda u: -u['leverage']): print(u['team_a'], 'vs', u['team_b'], u['leverage'])
lcols = ['season', 'week', 'winner', 'loser', 'wpts', 'lpts', 'w_before', 'l_before', 'w_if_win', 'w_if_loss', 'l_if_win', 'l_if_loss', 'leverage']
if ALL:
    odds_all, lev_all = o_new, l_new
else:
    odds_all = [r for r in rd('odds') if int(r['season']) != Y] + o_new
    lev_all = [r for r in rd('leverage') if int(r['season']) != Y] + l_new
wr('odds', odds_all, ['season', 'week', 'owner', 'p_playoffs'])
wr('leverage', lev_all, lcols)

# ---- trades: each side's record and playoff odds going in; buyer = odds 25+ points above the partner, seller = 25+ below ----
OD = {(int(r['season']), int(r['week']), r['owner']): float(r['p_playoffs']) for r in odds_all}
fin = {(int(s['season']), s['owner']): s for s in SEAS}
def record(y, o, before):
    w = l = t = 0
    for g in GAMES:
        if int(g['season']) != y or int(g['week']) >= before: continue
        if g['tie'] == 'Y' and o in (g['winner'], g['loser']): t += 1
        elif g['winner'] == o: w += 1
        elif g['loser'] == o: l += 1
    return '%d-%d' % (w, l) + ('-%d' % t if t else '')
tr = rd('trades'); by = collections.defaultdict(list)
for r in tr: by[r['trade_id']].append(r)
sides = []
for tid, rows in sorted(by.items(), key=lambda kv: (int(kv[1][0]['season']), int(kv[1][0]['week']), kv[0])):
    y, wk = int(rows[0]['season']), int(rows[0]['week'])
    teams = sorted({r['to_owner'] for r in rows} | {r['from_owner'] for r in rows})
    od = {o: OD.get((y, max(wk - 1, 0), o)) for o in teams}
    for o in teams:
        other = [x for x in teams if x != o]
        if wk <= 1: role = 'Preseason swap'
        elif all(od[x] is not None for x in teams) and len(teams) == 2 and od[o] - od[other[0]] >= 0.25: role = 'Buyer'
        elif all(od[x] is not None for x in teams) and len(teams) == 2 and od[other[0]] - od[o] >= 0.25: role = 'Seller'
        else: role = 'Even swap'
        s = fin[(y, o)]; done = s['status'] == 'Complete'
        recv = [r for r in rows if r['to_owner'] == o]
        sides.append({'season': y, 'week': wk, 'trade_id': tid, 'owner': o, 'role': role, 'partner': ', '.join(other), 'record_at_trade': record(y, o, wk),
                      'playoff_odds_before': od[o] if od[o] is not None else '', 'received': '; '.join('%s (%s)' % (r['player'], r['position']) for r in recv),
                      'starter_pts_received_rest_of_season': round(sum(float(r['starter_pts_after'] or 0) for r in recv), 1),
                      'made_playoffs': ('Y' if int(s['seed']) <= 6 else 'N') if done else '', 'final_finish': s['final_rank'] if done else '',
                      'won_title': ('Y' if s['final_rank'] == '1' else 'N') if done else ''})
wr('tradeSides', sides, ['season', 'week', 'trade_id', 'owner', 'role', 'partner', 'record_at_trade', 'playoff_odds_before', 'received',
                         'starter_pts_received_rest_of_season', 'made_playoffs', 'final_finish', 'won_title'])

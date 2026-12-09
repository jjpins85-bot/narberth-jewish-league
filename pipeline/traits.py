"""Scouting reports and percentile tables, from completed seasons.
usage: python3 traits.py 2026   (2026 = season in progress, left out)
writes data/skills.csv (every owner ranked on each skill), data/traits.csv (top-third strengths, bottom-third weaknesses,
or the single best/worst skill marked mid-pack), data/pct.csv (score percentiles for the weekly report card)."""
import csv, io, os, sys, json, glob, collections, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
Y = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
LASTDONE = Y - 1
rd = lambda f: list(csv.DictReader(open('data/%s.csv' % f, encoding='utf-8')))
def wr(fn, rows):
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    open('data/%s.csv' % fn, 'w', encoding='utf-8').write(b.getvalue()); print('wrote', fn, len(rows))
S = [s for s in rd('seasons') if int(s['season']) <= LASTDONE]
G = [g for g in rd('games') if int(g['season']) <= LASTDONE]
R = [g for g in G if g['category'] == 'Regular Season']; PO = [g for g in G if g['category'] == 'Playoffs']
owners = sorted({s['owner'] for s in S}); nseas = collections.Counter(s['owner'] for s in S)
f = float
rows = []
for g in R:
    t = g['tie'] == 'Y'
    rows.append((int(g['season']), int(g['week']), g['winner'], f(g['winner_pts']), .5 if t else 1))
    rows.append((int(g['season']), int(g['week']), g['loser'], f(g['loser_pts']), .5 if t else 0))
wk = collections.defaultdict(list)
for y, w, o, p, r in rows: wk[(y, w)].append((o, p, r))
lg_season = {y: st.mean(p for (yy, w), xs in wk.items() if yy == y for _, p, _ in xs) for y in {r[0] for r in rows}}
lg_wk = {k: st.mean(p for _, p, _ in xs) for k, xs in wk.items()}
M = collections.defaultdict(dict)
rk = lambda w, l: '%d-%d' % (w, l)

acc = collections.defaultdict(list)
for y, w, o, p, r in rows: acc[o].append(p - lg_season[y])
for o, v in acc.items(): M['Scoring'][o] = (st.mean(v), '%+.1f pts/game vs league average' % st.mean(v))
luck = collections.defaultdict(float)
for k, xs in wk.items():
    n = len(xs) - 1
    for o, p, r in xs:
        luck[o] += r - (sum(p > q for _, q, _ in xs) + 0.5 * (sum(p == q for _, q, _ in xs) - 1)) / n
for o, v in luck.items():
    per = v / nseas[o]; M['Luck'][o] = (per, '%+.1f wins a season vs what the scoring deserved' % per)
cg = collections.defaultdict(lambda: [0, 0])
for g in R + PO:
    if g['tie'] == 'Y' or f(g['winner_pts']) - f(g['loser_pts']) >= 5: continue
    cg[g['winner']][0] += 1; cg[g['loser']][1] += 1
for o, (w, l) in cg.items():
    if w + l >= 8: M['Close games'][o] = (w / (w + l), rk(w, l) + ' in games decided by under 5 points')
pr = collections.defaultdict(lambda: [0, 0])
for g in PO:
    if g['tie'] == 'Y': continue
    pr[g['winner']][0] += 1; pr[g['loser']][1] += 1
for o, (w, l) in pr.items():
    if w + l >= 5: M['Playoffs'][o] = (w / (w + l), rk(w, l) + ' in playoff games')
sw = collections.defaultdict(list)
for y, w, o, p, r in rows: sw[(o, y)].append(p - lg_wk[(y, w)])
cons = collections.defaultdict(list)
for (o, y), v in sw.items():
    if len(v) > 5: cons[o].append(st.pstdev(v))
for o, v in cons.items(): M['Consistency'][o] = (-st.mean(v), 'weekly scores typically swing %.0f points' % st.mean(v))
fin = collections.defaultdict(list)
for s in S:
    y, o = int(s['season']), s['owner']; h = [[], []]
    for yy, w, oo, p, r in rows:
        if yy == y and oo == o: h[0 if w <= 7 else 1].append(p - lg_wk[(y, w)])
    if h[0] and h[1]: fin[o].append(st.mean(h[1]) - st.mean(h[0]))
for o, v in fin.items():
    m = st.mean(v); M['Finishing'][o] = (m, ('%+.1f pts/game better in the second half than the first' % m) if m >= 0 else ('%.1f pts/game worse in the second half than the first' % -m))
dv = collections.defaultdict(list)
for r in rd('draft'):
    y = int(r['season'])
    if y > LASTDONE or r['draft_type'] == 'Offline' or r['value_vs_typical'] == '' or r['position'] not in ('QB', 'RB', 'WR', 'TE'): continue
    dv[r['owner']].append(f(r['value_vs_typical']))
for o, v in dv.items():
    if len(v) >= 40: M['Drafting'][o] = (st.mean(v), '%+.1f spots per pick vs a typical pick at that price or slot' % st.mean(v))
ef = collections.defaultdict(lambda: [0, 0, 0])
for r in rd('team_weeks'):
    if r['optimal_pts'] and r['week_type'] == 'Regular Season' and int(r['season']) <= LASTDONE:
        x = ef[r['owner']]; x[0] += f(r['score']); x[1] += f(r['optimal_pts']); x[2] += 1
for o, (a, b, n) in ef.items():
    if n >= 26: M['Lineups'][o] = (a / b, '%.1f%% lineup efficiency, %.1f pts/week left on the bench' % (a / b * 100, (b - a) / n))
ww = collections.defaultdict(float); wn = collections.Counter()
for r in rd('player_seasons'):
    y = int(r['season'])
    if 2017 <= y <= LASTDONE and r['acquired'] == 'Undrafted': ww[r['owner']] += f(r['starter_pts'])
for s in S:
    if 2017 <= int(s['season']) <= LASTDONE: wn[s['owner']] += 1
for o, n in wn.items():
    if n >= 3: M['Waiver wire'][o] = (ww[o] / n, '%.0f starter points a season from undrafted pickups' % (ww[o] / n))

skills, out = [], []
for sk in M: M[sk] = {o: v for o, v in M[sk].items() if nseas[o] >= 3}     # owners need 3+ completed seasons to be ranked
for sk, d in M.items():
    order = sorted(d, key=lambda o: -d[o][0]); n = len(order)
    for i, o in enumerate(order):
        skills.append({'owner': o, 'skill': sk, 'rank': i + 1, 'of': n, 'pct': round(1 - i / (n - 1), 3) if n > 1 else 0.5, 'detail': d[o][1], 'value': round(d[o][0], 4)})
for o in owners:
    mine = sorted([s for s in skills if s['owner'] == o], key=lambda s: -s['pct'])
    if not mine: continue
    good = [s for s in mine if s['pct'] >= 0.67][:3]; bad = [s for s in reversed(mine) if s['pct'] <= 0.33][:3]
    gm, bm = 'N', 'N'
    if not good: good, gm = [mine[0]], 'Y'
    if not bad: bad, bm = [mine[-1]], 'Y'
    for kind, lst, mp in (('Strength', good, gm), ('Weakness', bad, bm)):
        for s in lst: out.append({'owner': o, 'kind': kind, 'mid_pack': mp, 'skill': s['skill'], 'rank': s['rank'], 'of': s['of'], 'detail': s['detail']})
wr('skills', skills); wr('traits', out)
for sk, d in M.items(): print(sk, len(d))

# percentiles: team scores (all seasons / last five) and starters by position (complete lineups, 2017 on)
POS = {1: 'QB', 2: 'RB', 3: 'WR', 4: 'TE', 5: 'K', 16: 'D/ST'}
def q(vals):
    v = sorted(vals); n = len(v)
    return [round(v[min(n - 1, int(round(p / 100 * (n - 1))))], 2) for p in range(101)]
pct = []
for era, lo in (('recent', LASTDONE - 4), ('all', 2004)):
    vals = [p for y, w, o, p, r in rows if y >= lo]
    pct += [{'grp': 'TEAM', 'era': era, 'pct': i, 'value': v, 'n': len(vals)} for i, v in enumerate(q(vals))]
bypos = {('recent', k): [] for k in POS.values()}; bypos.update({('all', k): [] for k in POS.values()})
for fn in sorted(glob.glob('data/espn20[0-9][0-9].json')):
    y = int(fn[-9:-5])
    if not (2017 <= y <= LASTDONE): continue
    Rj = json.load(open(fn)); reg = Rj['meta']['regWeeks']
    pp = {int(k): POS.get(v[1]) for k, v in Rj['players'].items()}
    for w, t, p, slot, pts in Rj['box']:
        if w > reg or slot in (20, 21) or not pp.get(p): continue
        bypos[('all', pp[p])].append(pts)
        if y >= LASTDONE - 4: bypos[('recent', pp[p])].append(pts)
for (era, pos), vals in bypos.items():
    if vals: pct += [{'grp': pos, 'era': era, 'pct': i, 'value': v, 'n': len(vals)} for i, v in enumerate(q(vals))]
wr('pct', pct)
for o in owners:
    print(o, ' | '.join('%s %s (%d/%d)%s' % (t['kind'][0], t['skill'], t['rank'], t['of'], '*' if t['mid_pack'] == 'Y' else '') for t in out if t['owner'] == o))

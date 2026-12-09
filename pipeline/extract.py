"""Rebuild data/espn<Y>.json from the browser tool's saved answers ('B64|i|...|END' pieces of window.__NJb64).
usage: python3 extract.py <saved file> [<saved file> ...]"""
import json, re, sys, base64, gzip, os
HERE = os.path.dirname(os.path.abspath(__file__))
parts = {}
for fn in sys.argv[1:]:
    t = open(fn).read()
    for m in re.finditer(r'B64\|(\d+)\|([A-Za-z0-9+/=]+)\|END', t): parts[int(m.group(1))] = m.group(2)
assert parts and sorted(parts) == list(range(len(parts))), 'missing pieces: have %s' % sorted(parts)
D = json.loads(gzip.decompress(base64.b64decode(''.join(parts[i] for i in range(len(parts))))))
for y, R in D.items():
    json.dump(R, open(os.path.join(HERE, 'data', 'espn%s.json' % y), 'w'))
    print('data/espn%s.json' % y, R['meta']['draftType'], 'through week', R['last'], 'box', len(R['box']), 'games', len(R['tot']) // 2)

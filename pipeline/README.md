# Narberth Jewish League pipeline

Everything that builds the NJL history site (`../index.html`, https://jjpins85-bot.github.io/narberth-jewish-league/)
and feeds the Claude dashboard. League: ESPN 7374, 10 teams, 2004 to now.

## Folder

| Path | What it is |
|---|---|
| `data/espn<Y>.json` | Raw ESPN pull per season (owner names only; ESPN member ids are stripped by `build.py`) |
| `data/games.csv`, `data/seasons.csv` | Game and team-season history. Finished seasons are kept as they are; the season in progress is rebuilt from ESPN |
| `data/*.csv` (the rest) | Built by the scripts below: team_weeks, lineups<Y>, draft, trades, player_seasons, odds, odds<Y>, upcoming<Y>, leverage, tradeSides, skills, traits, pct |
| `data/bios.csv`, `data/recaps.csv`, `data/features.csv` | Written content: owner bios (through 2025), season recaps, special reports for the current season |
| `espn_pull.js` | Browser snippet that pulls seasons from ESPN (needs Jason's signed-in browser) |
| `extract.py` | Turns the pull's saved pieces into `data/espn<Y>.json` |
| `build.py <Y> <last week>` | games/seasons for the season in progress, plus team_weeks, lineups, draft, trades, player_seasons for every season |
| `odds.py <Y>` / `odds.py all <Y>` | Playoff odds by week, leverage, next week's games, buyer/seller roles for trades |
| `traits.py <Y>` | Scouting reports (skills, traits) and percentile tables from finished seasons; rerun once a season ends |
| `page.html`, `shell/` | Page source (same page as the dashboard) and the standalone wrapper |
| `build_site.py <out> "<as of>"` | Bakes the standalone site with Playwright |
| `port_page.py` | One-time record of how the page was ported from the Real Life page; not part of the weekly run |

## Weekly run

1. **Pull.** In the browser pane on fantasy.espn.com, run `espn_pull.js` with `YEARS = [2026]` and `LAST` = last completed week. Poll `window.__NJlog` until "all done", fetch `window.__NJb64` in 200,000-character pieces, then `python3 extract.py <saved files>`.
2. **Rebuild.** `python3 build.py 2026 <LAST> && python3 odds.py 2026`. Check the printed standings against ESPN.
3. **Write** (if asked). Previews and reports go in `data/features.csv` (id, season, as_of_week, kicker, title, body, order). Paragraphs are separated by blank lines; a paragraph starting `## ` renders as a subheading. Fact-check every number before publishing.
4. **Dashboard (optional).** The Claude dashboard (artifact `f6f025c9-…`) is shared publicly, and Claude can't change a public dashboard's data. It is frozen at 2026 Week 6 unless Jason turns off public sharing first. If he does: upload each changed CSV as an asset, point its `datasets/<id>` doc at the new blob (titles and descriptions in `datasets.json`), and set `files/index.html` to `page.html`.
5. **Site.** `python3 build_site.py ../index.html "2004 through 2026 Week N, as of <date>."`, then commit and push.

After the season: add the final standings and playoff games to games/seasons (`build.py` only rebuilds the regular season of the season in progress; take the playoff results from ESPN's `schedule`), set the season's status to Complete with final ranks, rerun `odds.py all <Y+1>` next year and `traits.py`, and write the season recap and bio updates.

## League rules baked into the numbers

- 10 teams, 6 make the playoffs (top 2 get byes), no reseeding: 1 plays the 4/5 winner, 2 plays the 3/6 winner. Regular season 13 weeks through 2020, 14 since 2021.
- Seeding: record, then total points (2004–2006 used head-to-head; the odds model approximates those years with points).
- Drafts: 2004 offline (no real order), snake 2005–2010, auction since 2011. A pick's "slot" is its order at its position, or its price rank at its position in auctions; draft value compares the finish with picks at the same slot in other seasons.
- Box scores: starters only before 2018 (complete lineups from 2017), bench and transactions from 2018.
- Records leave out consolation games except the 3rd place game.
- Owner rankings: 12 / 6 / 2 / 1 per title / 2nd / 3rd / playoff berth, plus 0.5 per net win and 1 per 100 points above average.

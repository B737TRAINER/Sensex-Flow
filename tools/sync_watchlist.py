#!/usr/bin/env python3
"""Update watchlist.json from TradingView watchlists.

Input (stdin or a file path argument): the JSON reply of the TradingView connector's list-watchlists tool,
i.e. {"watchlists": [{"name": ..., "symbols": ["NASDAQ:AAPL", "###Section", ...]}, ...]}.
Keeps only US stocks/ETFs (the app ignores everything else), in list order, de-duplicated.
Writes watchlist.json next to index.html only when the set of symbols changed, and prints CHANGED or UNCHANGED.
"""
import json, sys, datetime, pathlib, re

US = {'NASDAQ', 'NYSE', 'AMEX', 'NYSEARCA', 'ARCA', 'BATS'}
src = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
syms = []
for wl in src.get('watchlists', []):
    for s in wl.get('symbols', []):
        m = re.fullmatch(r'([A-Z]+):([A-Z0-9.]{1,12})', str(s).strip().upper())
        if m and m.group(1) in US and s.upper() not in syms:
            syms.append(s.upper())

out = pathlib.Path(__file__).resolve().parent.parent / 'watchlist.json'
old = json.loads(out.read_text()).get('symbols') if out.exists() else None
if old == syms:
    print('UNCHANGED', len(syms)); sys.exit(0)
out.write_text(json.dumps({'updated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                           'source': 'TradingView watchlists (US stocks and ETFs only)', 'symbols': syms}, indent=1) + '\n')
print('CHANGED', len(syms), ' '.join(syms))

"""Daily paper-trading signals for F&O Flow (India). Runs after the close; writes signals.json.

M1: the 10 F&O stocks with the most net buying over the last 21 sessions, as a share of their turnover
    (the app's formula on 1-minute candles: share bought = (close-low)/(high-low)).
P1: the 10 biggest price gainers over the last 21 sessions (comparison).
Each rule keeps a paper portfolio: buy 10 equal amounts at the close, hold 21 sessions, sell at the close
and buy the new 10, minus 0.35% per round trip. NIFTY is the Nifty 50 held throughout.
Paper trading only: no orders are placed. Not investment advice.
"""
import json, os, re, sys, time, urllib.request, urllib.parse, urllib.error
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'signals.json')
API = 'https://api.upstox.com/v3/historical-candle'
UA = {'Accept': 'application/json', 'User-Agent': 'fno-flow-signals/1.0'}
LOOK, HOLD, TOP, COST = 21, 21, 10, 0.0035
IST = timezone(timedelta(hours=5, minutes=30))

last = [0.0]
def get(url):
    for attempt in range(5):
        wait = 0.5 - (time.time() - last[0])
        if wait > 0: time.sleep(wait)
        last[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)['data']['candles']
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500: time.sleep(10 * (attempt + 1)); continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (attempt + 1))
    raise RuntimeError('gave up')


def universe():
    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    return json.loads(re.search(r'const IN_UNIVERSE = (\[.*?\]\]);', s).group(1))


def days_of(key, today):
    """Per session: net buying value, turnover, close, from 1-minute candles of the last ~60 days."""
    k = urllib.parse.quote(key, safe='')
    a, b = today - timedelta(days=59), today - timedelta(days=30)
    candles = get(f'{API}/{k}/minutes/1/{b}/{a}') + get(f'{API}/{k}/minutes/1/{today}/{b + timedelta(days=1)}')
    out = {}
    for ts, o, h, l, c, v, *_ in sorted(candles):
        d = out.setdefault(ts[:10], {'net': 0.0, 'to': 0.0})
        share = (c - l) / (h - l) if h > l else 0.5
        d['net'] += (2 * share - 1) * v * c; d['to'] += v * c; d['c'] = c
    return out


def main():
    today = datetime.now(IST).date()
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}
    nifty = {d[0][:10]: d[4] for d in get(f"{API}/{urllib.parse.quote('NSE_INDEX|Nifty 50', safe='')}/days/1/{today}/{today - timedelta(days=90)}")}
    sessions = sorted(nifty)
    S = sessions[-1]
    if datetime.now(IST).date().isoformat() == S and datetime.now(IST).hour * 60 + datetime.now(IST).minute < 15 * 60 + 40:
        S = sessions[-2]; sessions = sessions[:-1]            # today's session isn't over yet: use the last full one
    if old.get('session') == S and '--force' not in sys.argv:
        print('UNCHANGED', S); return
    uni = universe(); data, failed = {}, []
    for sym, isin, sector in uni:
        try: data[sym] = days_of('NSE_EQ|' + isin, today)
        except Exception as e: failed.append(sym)
    win = sessions[-LOOK:]                                    # the last 21 full sessions
    rows = []
    for sym, isin, sector in uni:
        d = data.get(sym)
        if not d or any(x not in d for x in win) or S not in d: continue
        net = sum(d[x]['net'] for x in win); to = sum(d[x]['to'] for x in win)
        p0 = d.get(sessions[-LOOK - 1], {}).get('c')
        rows.append({'sym': sym, 'sector': sector, 'price': d[S]['c'], 'flow': net / to if to else 0,
                     'flowCr': round(net / 1e7, 1), 'move': (d[S]['c'] / p0 - 1) if p0 else None})
    price = {r['sym']: r['price'] for r in rows}
    picks = {
        'M1': sorted(rows, key=lambda r: -r['flow'])[:TOP],
        'P1': sorted([r for r in rows if r['move'] is not None], key=lambda r: -r['move'])[:TOP],
    }
    ports = old.get('portfolios', {})
    for rule in ('M1', 'P1'):
        p = ports.setdefault(rule, {'value': 1.0, 'open': None, 'closed': []})
        o = p['open']
        if o:
            for sym in o['entry']:                                # keep the last price we know
                if sym in price: o['last'][sym] = price[sym]
            g = sum(o['last'][s] / o['entry'][s] for s in o['entry']) / len(o['entry'])
            if sum(1 for x in sessions if x > o['start']) >= HOLD:  # held 21 sessions: sell at this close
                ret = g * (1 - COST) - 1; p['value'] = o['base'] * (1 + ret)
                p['closed'].append({'start': o['start'], 'end': S, 'ret': round(ret, 5),
                                    'nifty': round(nifty[S] / o['nifty'] - 1, 5), 'stocks': list(o['entry'])})
                o = p['open'] = None
            else:
                p['value'] = o['base'] * g
        if not o:
            ent = {r['sym']: r['price'] for r in picks[rule]}
            p['open'] = {'start': S, 'entry': ent, 'last': dict(ent), 'nifty': nifty[S], 'base': p['value']}
        p['value'] = round(p['value'], 6)
        p['open']['held'] = sum(1 for x in sessions if x > p['open']['start'])   # sessions held so far (sells at 21)
    hist = old.get('history', [])
    n0 = old.get('niftyStart', nifty[S])
    hist = [h for h in hist if h['date'] != S] + [{'date': S, 'M1': ports['M1']['value'], 'P1': ports['P1']['value'],
                                                     'NIFTY': round(nifty[S] / n0, 6)}]
    out = {'updated': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'session': S,
           'started': old.get('started', S), 'niftyStart': n0, 'nifty': nifty[S],
           'rules': {'look': LOOK, 'hold': HOLD, 'top': TOP, 'cost': COST},
           'picks': {k: [{'sym': r['sym'], 'sector': r['sector'], 'price': r['price'], 'flowPct': round(r['flow'] * 100, 2),
                          'flowCr': r['flowCr'], 'movePct': None if r['move'] is None else round(r['move'] * 100, 2)} for r in v]
                     for k, v in picks.items()},
           'portfolios': ports, 'history': hist, 'failed': failed,
           'note': 'Paper trading only. No orders are placed. Not investment advice.'}
    json.dump(out, open(OUT, 'w'), separators=(',', ':'))
    print('CHANGED', S, 'stocks', len(rows), 'failed', len(failed))


if __name__ == '__main__':
    main()

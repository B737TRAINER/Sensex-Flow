// F&O Flow · US data relay (Cloudflare Worker, free plan)
// The app asks for up to 45 symbols at a time; this fetches each symbol's candles from Yahoo Finance
// and returns them in one small JSON reply that the app is allowed to read (CORS).
//   GET /?k=m&s=AAPL,MSFT,...   today's 1-minute candles (regular session; last session when closed)
//   GET /?k=d&s=AAPL,MSFT,...   daily candles for the last ~13 months (for 1M / 6M / 1Y)
// Replies are cached for 30 s (minute data; 5 s when one stock is asked for, as the app's Live chart does)
// or 6 h (daily data), so several phones share one fetch.

const ALLOWED_ORIGINS = ['https://b737trainer.github.io'];
const MAX_SYMBOLS = 45;                       // free plan allows 50 outgoing requests per call
const UA = 'Mozilla/5.0 (compatible; FnOFlow/1.0)';

export default {
  async fetch(request, env, ctx) {
    const origin = request.headers.get('Origin') || '';
    const cors = {
      'Access-Control-Allow-Origin': ALLOWED_ORIGINS.includes(origin) ? origin : ALLOWED_ORIGINS[0],
      'Access-Control-Allow-Methods': 'GET, OPTIONS',
      'Vary': 'Origin',
    };
    if (request.method === 'OPTIONS') return new Response(null, {headers: cors});
    if (request.method !== 'GET') return new Response('Method not allowed', {status: 405, headers: cors});

    const url = new URL(request.url);
    const kind = url.searchParams.get('k') === 'd' ? 'd' : 'm';
    const symbols = [...new Set((url.searchParams.get('s') || '').split(','))]
      .filter(s => /^\^?[A-Z0-9.\-]{1,12}$/.test(s)).slice(0, MAX_SYMBOLS);
    if (!symbols.length) return new Response('F&O Flow US relay is running.', {headers: {...cors, 'Content-Type': 'text/plain'}});

    const cacheKey = new Request(`https://relay.cache/${kind}/${symbols.join(',')}`);
    const cached = await caches.default.match(cacheKey);
    if (cached) return withHeaders(cached, cors);

    const now = Math.floor(Date.now() / 1000);
    const query = kind === 'm'
      ? 'interval=1m&range=1d&includePrePost=false'
      : `interval=1d&period1=${now - 400 * 86400}&period2=${now + 86400}`;
    const r4 = x => x == null ? null : Math.round(x * 1e4) / 1e4;

    const out = {};
    await Promise.all(symbols.map(async sym => {
      try {
        const res = await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(sym)}?${query}`,
          {headers: {'User-Agent': UA, 'Accept': 'application/json'}});
        if (!res.ok) { out[sym] = {e: 'HTTP ' + res.status}; return; }
        const j = (await res.json()).chart?.result?.[0];
        if (!j) { out[sym] = {e: 'no data'}; return; }
        const q = j.indicators?.quote?.[0] || {}, t = j.timestamp || [], rows = [];
        t.forEach((ts, i) => {
          if (q.close?.[i] == null || q.high?.[i] == null || q.low?.[i] == null) return;
          rows.push([ts, r4(q.open[i]), r4(q.high[i]), r4(q.low[i]), r4(q.close[i]), q.volume?.[i] || 0]);
        });
        out[sym] = {p: r4(j.meta?.chartPreviousClose ?? j.meta?.previousClose), c: rows};
      } catch (err) {
        out[sym] = {e: String(err).slice(0, 80)};
      }
    }));

    const age = kind === 'd' ? 21600 : symbols.length === 1 ? 5 : 30;
    const reply = new Response(JSON.stringify(out), {headers: {
      'Content-Type': 'application/json',
      'Cache-Control': `public, max-age=${age}`,
      ...cors,
    }});
    ctx.waitUntil(caches.default.put(cacheKey, reply.clone()));
    return reply;
  },
};

function withHeaders(res, headers) {
  const r = new Response(res.body, res);
  Object.entries(headers).forEach(([k, v]) => r.headers.set(k, v));
  return r;
}

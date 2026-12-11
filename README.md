# Sensex Flow

Live map of which of the 218 NSE F&O stocks are being bought and which are being sold today: the top 30 of each.

Open: https://b737trainer.github.io/Sensex-Flow/

- Data: Upstox public 1-minute candles, fetched directly by your browser, refreshed every 30 seconds while the market is open. Outside market hours it shows the last full session.
- "Bought" and "sold" are estimated from candles: each candle's volume is split by where it closed within its high-low range (close at the high = buying, close at the low = selling), summed in Rs crore.
- The stock list (`UNIVERSE`, symbol + ISIN + sector) lives at the top of the script in `index.html`; update it if NSE changes the F&O list.

## Tabs
- **Today**: live 1-minute candles, top 30 bought and top 30 sold.
- **1 Month / 6 Months / 1 Year**: the same estimate from daily candles over the last 21 / 126 / 248 sessions before today, compared with the Sensex or Nifty 50, plus a "today vs period" label for every stock (bought both, sold both, bought today after selling, sold today after buying).
- **All F&O / Sensex / Nifty 50 (India):** All F&O shows the 218 F&O stocks against the Sensex; Sensex shows only its 30 stocks and Nifty 50 only its 50, each against its own index (price at the top, "beat the index" count, 1M/6M/1Y comparison, Chart button). The smaller groups also need far fewer Upstox calls (about 30 or 50 per update instead of 219). Members are listed in `IN_MEMBERS` in index.html (Dec 2026) and need updating when the indices are rebalanced.

## Install as an app
- iPhone (Safari): open the link → Share → Add to Home Screen.
- Android (Chrome): open the link → ⋮ menu → Install app / Add to Home screen.

It opens full screen, updates every minute while the market is open (09:15–15:30 IST), and refreshes as soon as you reopen it.

## Using it
- **iPhone**: range buttons (Today / 1M / 6M / 1Y), search and Settings sit in the bar at the bottom. Tap any stock (chart or list) for its details; drag the sheet down to close.
- **iPad**: chart with a side panel for search and the selected stock; full tables below.
- **Laptop**: full flow view with boxes. Keys: ⌘K or / search, 1–4 switch range, R refresh, Esc clear.
- **Settings**: split the chart by buying/selling or price up/down, Automatic / Light / Dark (remembered), and Export spreadsheet (uses the iPhone share sheet, so it works in the home-screen app).
- The last data loaded is kept on the device, so the app opens with numbers straight away (marked "Saved data from …") while fresh data loads. Offline and Upstox errors show a message with Retry.

**Sectors · money flow:** a card under the chart with every sector as a bar (its net buying or selling for the selected range) and moving dots: green dots flow into sectors being bought right now, red dots flow out of sectors being sold right now (last few minutes; last 5 sessions on 1M/6M/1Y). ▲/▼ counts show how many of the sector's stocks were bought or sold. Tap a sector to search its stocks.

## USA market
Switch **India / USA** under the title. For the US, pick **S&P 500, Nasdaq-100, S&P 100 or Dow 30**; each is compared with its own index (S&P 500, Nasdaq-100, S&P 100, Dow Jones). Values are in $ million and times in New York time (market 9:30–16:00 ET). Links: `#us`, `#us-1m`, `#us-6m`, `#us-1y`.

US candles come from Yahoo Finance, which does not let web pages read them directly, so the app reads them through a small free relay: a Cloudflare Worker whose code is in `us-relay/worker.js`. It fetches up to 45 symbols per request and caches each reply for 30 seconds, so the refresh stays light. US groups refresh every 5 s (Dow 30, ★ Watchlist), 10 s (Nasdaq-100, S&P 100) or 15 s (S&P 500); minute replies are kept 5 s. India stays at 30 s. Yahoo's 1-minute volumes contain occasional glitches (one minute showing a whole day's shares), so for US data any minute above 10× the stock's median minute that day is capped; the buy/sell formula is the same as for India.

**Stock chart (India and US):** tap **Chart** under the title (it opens the stock you selected, or the index), or **Open … chart** in a stock's details. **Live** draws 1m / 5m / 15m candles with volume from the app's own data (Upstox for India, Yahoo for the US), updated every 5 seconds while the market is open; it costs one extra request each time it updates, only while the chart is open (the relay keeps single-stock replies for 5 s). For the US there is also a **TradingView** view with TradingView's free chart widget (indicators, drawing tools; prices may be 15 minutes delayed; indexes are shown through their index funds SPY, QQQ, OEF, DIA). India has the Live view only, because the free widget has no NSE data. **Open in TradingView ↗** opens the same symbol on tradingview.com or in the TradingView app (NSE:… / BSE:SENSEX for India), where your own account and its live data apply. Every tap reuses the same TradingView tab, so on iPad you can keep the app and TradingView side by side in Split View.

**★ Watchlist (US):** your TradingView watchlist's US stocks and ETFs as their own group. Sync it with a link of the form `https://b737trainer.github.io/Sensex-Flow/#us-w=NASDAQ:AAPL,NASDAQ:TSLA,...`, or in Settings → **TradingView watchlist** import the file from TradingView (watchlist menu → Export list). The list is saved only on your device; the link part after `#` is never sent to any server. Indices, futures, forex and crypto in the list are skipped. `watchlist.json` (US tickers only, public like the rest of the site) is refreshed from TradingView by an hourly scheduled check using `tools/sync_watchlist.py`; the app reads it on open and follows changes.

### Set up the relay (once, free)
1. Sign in at dash.cloudflare.com → **Workers & Pages** → **Create** → **Create Worker**.
2. Name it **fno-flow-us** → **Deploy**.
3. **Edit code** → delete the sample → paste everything from `us-relay/worker.js` → **Deploy**.
4. The app expects `https://fno-flow-us.<your-subdomain>.workers.dev`. If yours is different, open the app → USA → Settings → **US data relay** and paste the address.

The stock lists (`US_UNIVERSE` in `index.html`) are as of December 2026; update them when the indexes change.

**Signals · paper trading (India):** the Signals button opens a paper portfolio for two monthly rules: **M1**, the 10 F&O stocks with the most net buying over the last 21 trading days (as a share of turnover), and **P1**, the 10 biggest 1-month price gainers, both against the Nifty 50. Each buys 10 equal amounts at the close, holds 21 trading days, then switches to the new top 10, with 0.35% taken off per round trip. Nothing is bought or sold and nothing about you is stored. `tools/signals.py` works this out before each open for the previous trading day from Upstox 1-minute candles (about 440 calls, on GitHub's computers, not your phone) and publishes `signals.json`; it is run by the GitHub Action in `.github/workflows/signals.yml` at 08:17 IST (retry 10:17) Tuesday to Saturday, for the previous day's close, because Upstox adds a day to its history only the next morning. A 3-year backtest found M1 ahead of the Nifty by about 5% a year after costs but not reliably, so this is for watching, not for trading. Not investment advice.

# Sensex Flow

Live map of which of the 218 NSE F&O stocks are being bought and which are being sold today: the top 30 of each.

Open: https://b737trainer.github.io/Sensex-Flow/

- Data: Upstox public 1-minute candles, fetched directly by your browser, refreshed once a minute while the market is open. Outside market hours it shows the last full session.
- "Bought" and "sold" are estimated from candles: each candle's volume is split by where it closed within its high-low range (close at the high = buying, close at the low = selling), summed in Rs crore.
- The stock list (`UNIVERSE`, symbol + ISIN + sector) lives at the top of the script in `index.html`; update it if NSE changes the F&O list.

## Tabs
- **Today**: live 1-minute candles, top 30 bought and top 30 sold.
- **1 Month / 6 Months / 1 Year**: the same estimate from daily candles over the last 21 / 126 / 248 sessions before today, compared with the Sensex, plus a "today vs period" label for every stock (bought both, sold both, bought today after selling, sold today after buying).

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

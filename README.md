# Sensex Flow

Live map of which Sensex stocks are being bought and which are being sold today.

Open: https://b737trainer.github.io/Sensex-Flow/

- Data: Upstox public 1-minute candles, fetched directly by your browser, refreshed every 30 seconds while the market is open. Outside market hours it shows the last full session.
- "Bought" and "sold" are estimated from candles: each candle's volume is split by where it closed within its high-low range (close at the high = buying, close at the low = selling), summed in Rs crore.
- The stock list lives at the top of the script in `index.html` (`SENSEX`); update it if BSE reshuffles the index.

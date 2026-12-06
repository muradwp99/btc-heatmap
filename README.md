# BTC liquidity heatmap

Live page: https://muradwp99.github.io/btc-heatmap/

A Bookmap-style heatmap of the Bitcoin order book, built as one HTML file. It reads only public market data,
in the visitor's own browser:

- order books: Binance spot BTC/USDT (live), OKX BTC-USDT perpetual (with order counts), the Coinbase
  BTC-USD full book (every price level, with order counts), Bybit perpetual, Kraken and Bitstamp;
- trades and 1-minute bars: Binance spot;
- futures positioning: Bybit open interest, account long/short ratio, funding;
- liquidations: OKX (recent) and Bybit (live).

Walls are labelled WHALE (one player, 1 to 3 big orders) or CROWD (many small orders), with how long they
have stood; walls that are pulled or eaten are marked on the chart.

The liquidation map is an estimate (new open interest spread over 10x to 100x leverage), not real orders.
Information only, not advice.

History: `recorder.py` runs every 5 minutes on GitHub Actions (`.github/workflows/record-book.yml`) and keeps
a rolling 24-hour snapshot file on the one-commit `data` branch, which the page loads when it opens. The
page also keeps 24 hours of its own recording in the visitor's browser.

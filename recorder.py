"""Record one coarse snapshot of the Coinbase BTC-USD full order book into a rolling 24-hour history file.

The heatmap page (btc_orderbook_heatmap.html) loads this file so it can show past order book walls the
moment it opens. Meant to run every 5 minutes (GitHub Actions schedule, or Task Scheduler on a PC).
Only the Python standard library is used.

File format: {"bin": 25, "cadence_ms": 300000, "source": ..., "updated": ms,
              "snaps": [[time_ms, first_row, [BTC x 100 per $25 row, ...]], ...]}
Row i covers prices (first_row + i) * 25 to (first_row + i + 1) * 25, bids and asks added together.

Usage: python recorder.py heatmap/data/history.json
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

URL = "https://api.exchange.coinbase.com/products/BTC-USD/book?level=2"   # every price level, public
BIN = 25                      # dollars per row
LO, HI = 0.4, 1.7             # keep rows from 40 % to 170 % of the mid price
KEEP_MS = 24 * 3600 * 1000    # rolling window
CADENCE_MS = 5 * 60 * 1000


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "history.json")
    try:
        hist = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        hist = {}
    req = urllib.request.Request(URL, headers={"User-Agent": "btc-heatmap-recorder"})
    with urllib.request.urlopen(req, timeout=60) as r:
        book = json.load(r)
    mid = (float(book["bids"][0][0]) + float(book["asks"][0][0])) / 2
    base = int(mid * LO // BIN)
    n = int(mid * (HI - LO) // BIN) + 2
    rows = [0.0] * n
    for side in ("bids", "asks"):
        for level in book[side]:
            i = int(float(level[0]) // BIN) - base
            if 0 <= i < n:
                rows[i] += float(level[1])
    now = int(time.time() * 1000)
    snaps = [s for s in hist.get("snaps", []) if now - s[0] <= KEEP_MS]
    snaps.append([now, base, [round(v * 100) for v in rows]])
    out = {"bin": BIN, "cadence_ms": CADENCE_MS, "source": "Coinbase BTC-USD full order book",
           "updated": now, "snaps": snaps}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"mid {mid:,.2f}, {n} rows, {sum(rows):,.1f} BTC in range, {len(snaps)} snapshots, "
          f"{path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()

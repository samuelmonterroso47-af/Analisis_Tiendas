"""Market scanner data pull. Plain Python + ccxt, public data, no AI.
Looks 24h ahead in data/calendar.csv (approved rows only) and 2h back in prices.
Writes reports/scan_latest.json; the researcher turns it into cards. Missing is marked missing."""
import csv, json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
COINS = ["BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT"]
MAX_AGE = 10                                   # minutes


def exchange():
    import ccxt
    ex = ccxt.binance({"options": {"fetchMarkets": ["spot"], "fetchCurrencies": False}})
    ex.requests_trust_env = True
    ex.session.trust_env = True
    ex.urls["api"]["public"] = "https://data-api.binance.vision/api/v3"   # public-data host
    return ex


def calendar(now, path=ROOT / "data/calendar.csv"):
    out = []
    for r in csv.DictReader(open(path)):
        t = pd.Timestamp(r["event_time_utc"])
        t = t.tz_localize("UTC") if t.tzinfo is None else t
        if r["approved"].strip().lower() == "yes" and now <= t <= now + pd.Timedelta(hours=24):
            out.append(r)
    return out


def round_step(p):
    k = 10 ** np.floor(np.log10(p))
    return k * (0.1 if p / k < 5 else 0.5)


def look(h1, m5, now):
    """h1, m5: rows [ms, open, high, low, close, volume]. Facts only, no prediction."""
    age = (now.timestamp() * 1000 - m5[-1][0]) / 60000 - 5      # minutes since the last candle closed
    if age > MAX_AGE:
        return {"skipped": f"data {age:.0f} minutes old"}
    last, two = m5[-1][4], m5[-24:]
    hi, lo, before = max(r[2] for r in two), min(r[3] for r in two), two[0][1]
    step = round_step(before)
    up, down = (np.floor(before / step) + 1) * step, (np.ceil(before / step) - 1) * step
    vol, usual = sum(r[5] for r in two) / 2, np.mean([r[5] for r in h1[-169:-1]])
    return {"price": last, "move_2h_pct": round(100 * (last / before - 1), 3),
            "hourly_volume_vs_7d_average": round(float(vol / usual), 2),
            "round_number_broken": [float(x) for x, hit in ((up, hi >= up), (down, lo <= down)) if hit]}


def main():
    if (ROOT / "STOP.flag").exists():
        sys.exit("STOP.flag exists: no scan.")
    now = pd.Timestamp.now("UTC")
    ex = exchange()
    hours = {int(h) for h in pd.date_range(now - pd.Timedelta(hours=2), now, freq="min").hour}
    funding = [str(t) for t in pd.date_range(now.floor("D"), periods=7, freq="8h") if now <= t <= now + pd.Timedelta(hours=24)]
    r = {"utc": now.isoformat(timespec="seconds"), "ahead_24h": {"funding_times": funding, "calendar": calendar(now)},
         "sessions_last_2h": [n for n, h in (("London open 08 UTC", 8), ("New York open 14 UTC", 14)) if h in hours],
         "weekend": bool(now.dayofweek >= 5), "coins": {},
         "missing": ["liquidations: no public feed reachable", "live funding rate: exchange refuses this location"]
         + ([] if calendar(now) else ["token unlocks and index changes: no approved dates in data/calendar.csv"])}
    for c in COINS:
        try:
            r["coins"][c] = look(ex.fetch_ohlcv(c, "1h", limit=200), ex.fetch_ohlcv(c, "5m", limit=30), now)
        except Exception as e:
            r["coins"][c] = {"skipped": f"missing: {type(e).__name__}: {str(e)[:120]}"}
    (ROOT / "reports/scan_latest.json").write_text(json.dumps(r, indent=1))
    print(json.dumps(r, indent=1))


if __name__ == "__main__":
    main()

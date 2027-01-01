"""Downloads public Binance USDT-M futures history (1h candles + funding) and splits it once.

First 75% of the calendar -> data/research/   (everyone may read it)
Last 25%                  -> data/holdout/    (only backtest/backtest.py --final may read it)
Prints no holdout prices. Usage: python3 data/download.py
"""
import io, json, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/futures/um/monthly"
COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"]
START, END = "2020-01", "2026-11"
HERE = Path(__file__).resolve().parent
KCOLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume",
         "trades", "taker_base", "taker_quote", "ignore"]


def get(url):
    for n in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if n == 3: raise
        except OSError:
            if n == 3: raise
        time.sleep(2 ** n)


def month(job):
    kind, coin, m = job
    path = f"klines/{coin}/1h/{coin}-1h-{m}" if kind == "k" else f"fundingRate/{coin}/{coin}-fundingRate-{m}"
    raw = get(f"{BASE}/{path}.zip")
    if raw is None:
        return job, None
    z = zipfile.ZipFile(io.BytesIO(raw))
    text = z.read(z.namelist()[0]).decode()
    header = 0 if text[0].isalpha() else None
    df = pd.read_csv(io.StringIO(text), header=header)
    if kind == "k":
        df.columns = KCOLS
    else:
        df.columns = ["calc_time", "interval_hours", "rate"]
    return job, df


def main():
    if any((HERE / "holdout").glob("*.csv")) and "--force" not in sys.argv:
        sys.exit("History already split. Re-splitting would leak hidden data; refusing.")
    months = [str(p) for p in pd.period_range(START, END, freq="M")]
    jobs = [(k, c, m) for k in "kf" for c in COINS for m in months]
    with ThreadPoolExecutor(16) as ex:
        got = list(ex.map(month, jobs))
    missing = [j for j, d in got if d is None]
    t0, t1 = pd.Timestamp(START, tz="UTC"), pd.Timestamp(END, tz="UTC") + pd.offsets.MonthBegin(1)
    cut = (t0 + (t1 - t0) * 0.75).floor("D")
    report = {"start": str(t0), "end": str(t1), "holdout_starts": str(cut), "missing_months": missing, "gaps": {}}
    for coin in COINS:
        k = pd.concat([d for (a, c, _), d in got if a == "k" and c == coin and d is not None])
        k["time"] = pd.to_datetime(k.open_time, unit="ms", utc=True)
        k = k.drop_duplicates("time").sort_values("time")[["time", "open", "high", "low", "close", "volume", "quote_volume"]]
        full = pd.date_range(k.time.iloc[0], k.time.iloc[-1], freq="h")
        report["gaps"][coin] = len(full) - len(k)
        f = pd.concat([d for (a, c, _), d in got if a == "f" and c == coin and d is not None])
        f["time"] = pd.to_datetime(f.calc_time, unit="ms", utc=True).dt.round("h")
        f = f.drop_duplicates("time").sort_values("time")[["time", "rate", "interval_hours"]]
        for name, d in (("1h", k), ("funding", f)):
            d[d.time < cut].to_csv(HERE / "research" / f"{coin}_{name}.csv", index=False)
            d[d.time >= cut].to_csv(HERE / "holdout" / f"{coin}_{name}.csv", index=False)
        report[coin] = {"first": str(k.time.iloc[0]), "candles": len(k), "funding_rows": len(f)}
    (HERE / "split.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

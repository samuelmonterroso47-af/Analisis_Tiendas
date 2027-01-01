"""Paper engine. Plain Python, no AI, public prices, pretend money. It cannot send a real order.

Runs only strategies with approved=yes in reports/winners.csv whose file is still the locked one.
    python3 engine/paper_engine.py            runs until stopped (computer must stay on)
    python3 engine/paper_engine.py --once     one pass, to try it
"""
import csv, json, os, sys, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "backtest"), str(ROOT / "risk")]
import core, risk_wall

START, POLL, STALE, WINDOW = 10_000.0, 20, 60, 600   # balance, seconds between passes, price age, entry window
HOUR = 3_600_000
KEYS = ["id", "idea", "coin", "side", "signal_ms", "entry_ms", "entry", "stop", "qty", "exit_ms", "exit",
        "why", "pnl", "net_pct", "moved_as_predicted", "reason", "funding"]


class Feed:
    """Public Binance spot prices. No account, no key."""
    BASE = "https://data-api.binance.vision/api/v3/"

    def _get(self, path, **q):
        with urllib.request.urlopen(self.BASE + path + "?" + urllib.parse.urlencode(q), timeout=15) as r:
            return json.load(r)

    def now(self): return int(time.time() * 1000)

    def candles(self, coin, start=None, interval="1h"):
        q = {"symbol": coin, "interval": interval, "limit": 1000}
        if start: q["startTime"] = start
        d = pd.DataFrame([[float(x) for x in r[:8]] for r in self._get("klines", **q)],
                         columns=["ms", "open", "high", "low", "close", "volume", "close_ms", "quote_volume"])
        d["time"] = pd.to_datetime(d.ms, unit="ms", utc=True)
        return d

    def quote(self, coin):
        """bid, ask, time of the last public trade"""
        b = self._get("ticker/bookTicker", symbol=coin)
        t = self._get("aggTrades", symbol=coin, limit=1)[0]
        return float(b["bidPrice"]), float(b["askPrice"]), int(t["T"])


def atomic(path, text):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", newline="") as f:
        f.write(text); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)


class Engine:
    def __init__(self, feed, root=ROOT, strategies=None):
        self.feed, self.root, self.given = feed, Path(root), strategies
        self.file = self.root / "engine/state.json"
        (self.root / "engine").mkdir(exist_ok=True); (self.root / "reports").mkdir(exist_ok=True)
        self.s = json.loads(self.file.read_text()) if self.file.exists() else {
            "equity": START, "peak": START, "day": None, "week": None, "day_start": START,
            "week_start": START, "orders": {}, "spreads": {}, "paused": {}, "checked": None}

    # ---- storage: the state file is the single truth; both CSVs are rebuilt from it ----
    def save(self):
        atomic(self.file, json.dumps(self.s))
        for name, taken in (("paper_trades.csv", True), ("skipped.csv", False)):
            rows = [o for o in self.s["orders"].values() if o["taken"] == taken]
            out = [",".join(KEYS)] + [",".join(str(o.get(k, "")).replace(",", ";") for k in KEYS) for o in rows]
            atomic(self.root / "reports" / name, "\n".join(out) + "\n")

    def strategies(self):
        if self.given is not None:
            return self.given
        path, out = self.root / "reports/winners.csv", []
        for r in csv.DictReader(open(path)) if path.exists() else []:
            if r["approved"].strip().lower() == "yes" and r["rules_sha256"] == core.file_hash(r["idea"]):
                out.append((r["idea"], core.load_strategy(r["idea"])))
        return out

    def open_(self, taken=True):
        return [o for o in self.s["orders"].values() if o["taken"] == taken and not o["exit_ms"]]

    def account(self):
        return {**{k: self.s[k] for k in ("equity", "peak", "day_start", "week_start")},
                "open": [{"family": o["family"], "risk": o["risk"], "notional": o["qty"] * o["entry"]}
                         for o in self.open_()]}

    def calendar(self, now):
        t = pd.Timestamp(now, unit="ms", tz="UTC")
        day, week = str(t.date()), str((t - pd.Timedelta(days=t.dayofweek)).date())
        if day != self.s["day"]: self.s.update(day=day, day_start=self.s["equity"])
        if week != self.s["week"]: self.s.update(week=week, week_start=self.s["equity"])

    # ---- exits: always active, also with STOP.flag, stale prices or locks ----
    def close(self, o, ms, px, why):
        side = o["side"]
        net = side * (px / o["entry"] - 1) - 2 * o["cost"]
        o.update(exit_ms=int(ms), exit=px, why=why, net_pct=round(100 * net, 4),
                 moved_as_predicted=bool(side * (px / o["entry"] - 1) > 0))
        if o["taken"]:
            o["pnl"] = round(o["qty"] * o["entry"] * net, 4)
            self.s["equity"] += o["pnl"]
            self.s["peak"] = max(self.s["peak"], self.s["equity"])
            risk_wall.guard(self.account(), self.root)
            self.review(o["idea"])
        self.save()

    def exits(self, now):
        for o in self.open_(True) + self.open_(False):
            m = self.feed.candles(o["coin"], start=o["checked_ms"], interval="1m")
            for r in m.to_dict("records"):          # minute by minute, so downtime hides no stop
                if r["ms"] >= o["due_ms"]:
                    self.close(o, o["due_ms"], r["open"], "time"); break
                # the entry minute itself also holds prices from before the entry: start one later
                if r["ms"] > o["entry_ms"] - 60_000 and r["ms"] >= o["entry_ms"]:
                    if (r["low"] <= o["stop"]) if o["side"] > 0 else (r["high"] >= o["stop"]):
                        px = min(r["open"], o["stop"]) if o["side"] > 0 else max(r["open"], o["stop"])
                        self.close(o, r["ms"], px, "stop"); break
                if r["close_ms"] < now: o["checked_ms"] = int(r["ms"])

    def review(self, idea):
        """After each 20 closed trades: pause if under half moved as predicted AND the average is negative."""
        done = sorted((o for o in self.s["orders"].values() if o["taken"] and o["idea"] == idea and o["exit_ms"]),
                      key=lambda o: o["exit_ms"])
        if done and len(done) % 20 == 0:
            last = done[-20:]
            good, avg = sum(o["moved_as_predicted"] for o in last), sum(o["net_pct"] for o in last) / 20
            if good < 10 and avg < 0:
                self.s["paused"][idea] = f"{good}/20 as predicted, average {avg:.3f}%"

    # ---- entries ----
    def spread(self, coin, now, bid, ask):
        sp = (ask - bid) / ((ask + bid) / 2)
        h = self.s["spreads"].setdefault(coin, [])
        med = None
        if len(h) >= 24:                             # fewer than 24 hourly samples = missing, no entry
            v = sorted(x[1] for x in h); med = v[len(v) // 2]
        if not h or now - h[-1][0] >= HOUR: h.append([now, sp])
        self.s["spreads"][coin] = [x for x in h if x[0] > now - 7 * 24 * HOUR]
        return sp, med

    def entries(self, now):
        quotes = {}
        for coin in core.COINS:
            try:
                bid, ask, ms = self.feed.quote(coin)
                quotes[coin] = (bid, ask, ms, *self.spread(coin, now, bid, ask))
            except OSError as e:
                print("price missing:", coin, e)
        for idea, m in self.strategies():
            found = []
            for coin, q in quotes.items():
                c = self.feed.candles(coin)
                opens = c.set_index("time").open
                c = c[c.close_ms < now].set_index("time")     # closed candles only
                c["funding"] = float("nan")                   # no live funding source: missing, not guessed
                sig = m.signals(c, coin).fillna(0)
                # look back over every candle since the last pass, so a restart records what it missed
                since = self.s["checked"] or now - 2 * HOUR
                for t in sig.index[(sig != 0) & (c.close_ms > since - HOUR)]:
                    oid = f"{idea}-{coin}-{int(c.ms[t])}"     # unique: same signal, same ID, one order
                    if oid not in self.s["orders"]:
                        nxt = t + pd.Timedelta(hours=1)
                        then = float(opens[nxt]) if nxt in opens.index else None
                        found.append((oid, coin, int(sig[t]), int(c.ms[t]), then))
            live = [f for f in found if now - (f[3] + HOUR) <= WINDOW * 1000]
            used = sum(o["risk"] for o in self.open_() if o["family"] == m.FAMILY)
            free = max(0.0, risk_wall.PER_FAMILY - used / self.s["equity"])
            if free < 1e-5: free = 0.0                    # dust left by rounding is not a free slot
            share = free / len(live) * (1 - 1e-6) if live else 0
            for f in found:
                self.enter(idea, m, f, quotes[f[1]], share, now, f in live)

    def enter(self, idea, m, f, q, share, now, in_time):
        oid, coin, side, ms, then = f
        bid, ask, price_ms, sp, med = q
        entry = ask if side > 0 else bid
        began = now
        if not in_time and then:                     # expired: imagine the entry when it was due
            entry, began = then, ms + HOUR
        stop = entry * (1 - side * m.STOP)
        qty = risk_wall.size(self.s["equity"], share, entry, stop, core.COST) if share > 0 else 0.0
        o = {"id": oid, "idea": idea, "family": m.FAMILY, "coin": coin, "side": side, "signal_ms": ms,
             "entry_ms": began, "entry": entry, "stop": stop, "qty": qty, "cost": core.COST,
             "cost_pct": core.COST, "risk_pct": share, "risk": self.s["equity"] * share, "spread": sp, "spread_median": med,
             "due_ms": ms + HOUR + m.HOLD * HOUR, "checked_ms": began - began % 60_000, "exit_ms": None, "exit": "",
             "funding": "missing"}
        why = []
        if not in_time: why.append("signal expired")
        if now - price_ms > STALE * 1000: why.append("price older than 60 seconds")
        if idea in self.s["paused"]: why.append("strategy paused: " + self.s["paused"][idea])
        if not why: _, why = risk_wall.check(o, self.account(), self.root)
        o["taken"], o["reason"] = not why, "; ".join(why) or "passed the risk wall"
        self.s["orders"][oid] = o                    # skipped ones continue as imaginary trades
        self.save()

    def step(self):
        now = self.feed.now()
        self.calendar(now)
        self.exits(now)
        self.entries(now)
        self.s["checked"] = now
        self.save()


if __name__ == "__main__":
    e = Engine(Feed())
    print("PAPER ONLY. Approved strategies:", [i for i, _ in e.strategies()] or "none")
    while True:
        try:
            e.step()
            print(pd.Timestamp.now("UTC").strftime("%F %T"), f"equity {e.s['equity']:.2f}",
                  "open", len(e.open_()), "imaginary", len(e.open_(False)), flush=True)
        except (OSError, ValueError) as err:          # price feed trouble: wait and retry
            print("feed problem, no entries:", err, flush=True)
        if "--once" in sys.argv: break
        time.sleep(POLL)

"""Shared, plain-Python pieces: load history, simulate trades, log every trial. No AI here."""
import csv, hashlib, importlib.util, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"]
FEE = 0.0005        # per side, ASSUMED: Binance futures standard taker fee
SLIP = 0.0002       # per side, ASSUMED normal slippage
COST = FEE + SLIP                # normal cost per side
COST_HARD = FEE + 3 * SLIP       # triple slippage, used by the backtest gates
FAMILY_RISK = 0.005              # one behavior family may risk 0.5% of the account at once


def stop_if_flag():
    if (ROOT / "STOP.flag").exists():
        sys.exit("STOP.flag exists: nothing runs.")


def cutoff():
    return pd.Timestamp(json.loads((ROOT / "data/split.json").read_text())["holdout_starts"])


def _read(folder, coin):
    k = pd.read_csv(folder / f"{coin}_1h.csv", parse_dates=["time"]).set_index("time")
    f = pd.read_csv(folder / f"{coin}_funding.csv", parse_dates=["time"]).set_index("time")
    return k, f


def frame(k, f):
    """Hourly table without holes in the clock: missing candles stay empty, never filled.
    `funding` on a candle is the rate paid exactly at that candle's OPEN time."""
    k = k.reindex(pd.date_range(k.index[0], k.index[-1], freq="h", name="time"))
    k["funding"] = f["rate"].reindex(k.index)
    return k


def load_research(coin):
    return frame(*_read(ROOT / "data/research", coin))


def load_strategy(idea):
    path = ROOT / "strategies" / f"{idea}.py"
    spec = importlib.util.spec_from_file_location("strategy_" + idea.replace("-", "_"), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert len(m.SETTINGS) <= 3, "more than 3 settings"
    return m


def file_hash(idea):
    return hashlib.sha256((ROOT / "strategies" / f"{idea}.py").read_bytes()).hexdigest()


def check_lock(idea):
    locks = json.loads((ROOT / "strategies/locks.json").read_text())
    if locks.get(idea) != file_hash(idea):
        sys.exit(f"{idea}: rules are not locked or changed after locking. Refusing.")


def simulate(df, sig, stop, hold, cost, delay=0, allow_overlap=False):
    """One row per trade. Signal known at candle close; entry at the next open (plus `delay`).
    Stop is checked with each candle's extreme; a gap exits at the worse open. Timed exit at an open.
    `net` is the return on the money in the trade, after fees, slippage and funding."""
    o, h, l = (df[c].to_numpy() for c in ("open", "high", "low"))
    fund = df["funding"].fillna(0).to_numpy()
    t, s, out, busy = df.index, sig.to_numpy(), [], -1
    for i in np.flatnonzero(np.nan_to_num(s)):
        e = i + 1 + delay
        last = e + hold
        if last >= len(df) or (e <= busy and not allow_overlap):
            continue
        if np.isnan(o[e:last + 1]).any():
            continue
        side, entry = int(s[i]), o[e]
        level, x, px, why = entry * (1 - side * stop), last, o[last], "time"
        hit = (l[e:last] <= level) if side > 0 else (h[e:last] >= level)
        if hit.any():
            x = e + int(hit.argmax())
            px = level if x == e else (min(o[x], level) if side > 0 else max(o[x], level))
            why = "stop"
        paid = side * fund[e + 1:x + 1].sum()
        gross = side * (px / entry - 1)
        out.append((t[i], t[e], t[x], side, entry, px, why, gross, gross - 2 * cost - paid))
        busy = x
    return pd.DataFrame(out, columns=["signal", "entry_time", "exit_time", "side", "entry", "exit",
                                      "why", "gross", "net"])


def all_trades(m, frames, cost, **kw):
    parts = []
    for coin, df in frames.items():
        d = simulate(df, m.signals(df, coin), m.STOP, m.HOLD, cost, **kw)
        d.insert(0, "coin", coin)
        parts.append(d)
    return pd.concat(parts).sort_values(["entry_time", "coin"]).reset_index(drop=True)


def portfolio(trades, stop, cost):
    """Apply the 0.5% family cap: signals of the same hour share what is left of it.
    Returns the trades taken, with `pnl` as a fraction of the account. No leverage."""
    open_, taken = [], []
    for when, g in trades.groupby("entry_time"):
        open_ = [p for p in open_ if p[0] > when]
        free = FAMILY_RISK - sum(p[1] for p in open_)
        if free < 1e-9:
            continue
        r = free / len(g)
        for row in g.to_dict("records"):
            size = min(r / (stop + 2 * cost), 1 / len(COINS))
            row["pnl"] = size * row["net"]
            taken.append(row)
            open_.append((row["exit_time"], r))
    return pd.DataFrame(taken, columns=[*trades.columns, "pnl"])


def stats(t):
    if t.empty:
        return {"trades": 0, "return_pct": 0.0, "pf": 0.0, "maxdd_pct": 0.0, "win_pct": 0.0}
    p = t.sort_values("exit_time").pnl
    curve = np.r_[1.0, (1 + p).cumprod()]
    loss = -p[p < 0].sum()
    return {"trades": len(p), "return_pct": round(100 * (curve[-1] - 1), 2),
            "pf": round(float(p[p > 0].sum() / loss), 2) if loss else float("inf"),
            "maxdd_pct": round(100 * float((1 - curve / np.maximum.accumulate(curve)).max()), 2),
            "win_pct": round(100 * float((p > 0).mean()), 1)}


def log_trial(idea, stage, result, detail):
    with open(ROOT / "reports/trials.csv", "a", newline="") as f:
        csv.writer(f).writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), idea, stage,
                                result, json.dumps(detail, default=str)])


def bury(idea, stage, evidence):
    with open(ROOT / "ideas/graveyard.md", "a") as f:
        f.write(f"\n## {idea}\n- died: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC, stage: {stage}\n"
                f"- evidence: {evidence}\n- card and exact trigger: ideas/inbox.md, `## {idea}`\n")

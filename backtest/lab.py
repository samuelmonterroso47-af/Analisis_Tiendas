"""Strategy Lab: real event versus two fake twins (24h earlier, 24h later) and a BTC-only trade.
Research data only. Usage: python3 backtest/lab.py <id>"""
import sys
import numpy as np
import pandas as pd
import core


def shifted(sig, hours, hold):
    """Same trade on a shifted date. Dates whose window overlaps a real event are discarded."""
    real = sig.fillna(0).ne(0)
    near = real.rolling(2 * hold - 1, center=True, min_periods=1).max().eq(1)
    s = sig.fillna(0).shift(hours).fillna(0)
    return s.where(~near, 0)


def no_future_data(m, frames, cuts=6):
    """Cut history at several dates: earlier signals must not change."""
    bad = 0
    for c, df in frames.items():
        full = m.signals(df, c).fillna(0)
        for q in np.linspace(0.3, 0.95, cuts):
            n = int(len(df) * q)
            bad += int((m.signals(df.iloc[:n].copy(), c).fillna(0) != full.iloc[:n]).sum())
    return bad


def lab(m, frames):
    real = core.all_trades(m, frames, core.COST)
    mean = lambda d: round(100 * float(d.net.mean()), 4) if len(d) else None
    twins = {}
    for name, h in (("early", -24), ("late", 24)):
        parts = [core.simulate(df, shifted(m.signals(df, c), h, m.HOLD), m.STOP, m.HOLD, core.COST)
                 for c, df in frames.items()]
        twins[name] = pd.concat(parts)
    btc = frames["BTCUSDT"]
    b = [r.side * (btc.open[r.exit_time] / btc.open[r.entry_time] - 1) - 2 * core.COST
         for r in real.itertuples() if r.entry_time in btc.index and r.exit_time in btc.index]
    r = {"trades": len(real), "mean_after_fees_pct": mean(real),
         "early_twin_pct": mean(twins["early"]), "early_n": len(twins["early"]),
         "late_twin_pct": mean(twins["late"]), "late_n": len(twins["late"]),
         "btc_same_windows_pct": round(100 * float(np.nanmean(b)), 4) if b else None,
         "signals_changed_by_future_data": no_future_data(m, frames)}
    x, comps = r["mean_after_fees_pct"], (r["early_twin_pct"], r["late_twin_pct"], r["btc_same_windows_pct"])
    r["pass"] = bool(x is not None and x > 0 and None not in comps and all(x > y for y in comps)
                     and min(r["early_n"], r["late_n"]) >= 20 and r["signals_changed_by_future_data"] == 0)
    return r


if __name__ == "__main__":
    core.stop_if_flag()
    idea = sys.argv[1]
    core.check_lock(idea)
    r = lab(core.load_strategy(idea), {c: core.load_research(c) for c in core.COINS})
    core.log_trial(idea, "fake twins", "pass" if r["pass"] else "fail", r)
    if not r["pass"]: core.bury(idea, "fake twins", r)
    print(idea, r)

"""10-minute napkin test: 20 latest past events versus 20 ordinary periods at the same hour.
Research data only. Trigger comes from ideas/triggers/<id>.py; there is no strategy yet.
Usage: python3 backtest/napkin.py <id>"""
import importlib.util, sys
import numpy as np
import pandas as pd
import core


def trigger(idea):
    spec = importlib.util.spec_from_file_location("trig", core.ROOT / "ideas/triggers" / f"{idea}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def napkin(m, frames, seed=7):
    """Several coins firing in the same hour are ONE event: their moves are averaged."""
    rng, moves = np.random.default_rng(seed), {}
    for c, df in frames.items():
        ahead = df.open.shift(-1 - m.HOLD) / df.open.shift(-1) - 1
        s = m.signals(df, c).fillna(0)
        moves[c] = (ahead, s, s.ne(0).rolling(2 * m.HOLD + 1, center=True, min_periods=1).max().eq(1))
    ev = {}
    for c, (ahead, s, _) in moves.items():
        for t in s.index[s.ne(0) & ahead.notna()]:
            ev.setdefault(t, []).append((c, int(s[t])))
    chosen, last = [], None
    for t in sorted(ev, reverse=True):          # latest first, windows must not overlap
        if last is None or last - t >= pd.Timedelta(hours=m.HOLD):
            chosen.append(t); last = t
        if len(chosen) == 20: break
    real, fake = [], []
    for t in chosen:
        real.append(np.mean([d * moves[c][0][t] for c, d in ev[t]]))
        days = [d for d in range(-90, 91) if d]
        for d in rng.permutation(days):
            u = t + pd.Timedelta(days=int(d))
            if all(u in moves[c][0].index and not moves[c][2].get(u, True)
                   and pd.notna(moves[c][0][u]) for c, _ in ev[t]):
                fake.append(np.mean([s * moves[c][0][u] for c, s in ev[t]])); break
    fee = 2 * core.COST
    r = {"distinct_events_available": len(ev), "events": len(real), "controls": len(fake),
         "moved_as_predicted": int(np.sum(np.array(real) > 0)),
         "median_after_fees_pct": round(100 * float(np.median(real) - fee), 3) if real else None,
         "ordinary_median_after_fees_pct": round(100 * float(np.median(fake) - fee), 3) if fake else None,
         "from": str(chosen[-1]) if chosen else None, "to": str(chosen[0]) if chosen else None}
    r["pass"] = bool(len(real) == 20 and len(fake) == 20 and r["moved_as_predicted"] >= 12
                     and r["median_after_fees_pct"] > 0
                     and r["median_after_fees_pct"] > r["ordinary_median_after_fees_pct"])
    return r


if __name__ == "__main__":
    core.stop_if_flag()
    idea = sys.argv[1]
    r = napkin(trigger(idea), {c: core.load_research(c) for c in core.COINS})
    core.log_trial(idea, "napkin", "pass" if r["pass"] else "fail", r)
    with open(core.ROOT / "reports/napkin.md", "a") as f:
        f.write(f"\n## {idea}: {'PASS' if r['pass'] else 'FAIL'}\n\n| check | value |\n|---|---|\n" +
                "".join(f"| {k} | {v} |\n" for k, v in r.items()))
    if r["pass"]:
        with open(core.ROOT / "ideas/survivors.md", "a") as f: f.write(f"\n- {idea}: napkin passed, {r}\n")
    else:
        core.bury(idea, "napkin test", r)
    print(idea, r)

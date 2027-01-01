"""Backtest gates. All pass marks were set before testing.
python3 backtest/backtest.py <id>          research: 3 consecutive periods of the first 75%
python3 backtest/backtest.py --final <id>  hidden 25%, ONE read per idea, only after research passes"""
import csv, sys
from datetime import datetime, timezone
import pandas as pd
import core

PF, DD, N_ALL, N_HIDDEN = 1.2, 8.0, 120, 30
READS = core.ROOT / "reports/holdout_reads.csv"
WINNERS = core.ROOT / "reports/winners.csv"


def research(m, frames, start, end):
    t = core.portfolio(core.all_trades(m, frames, core.COST_HARD), m.STOP, core.COST_HARD)
    edges = pd.date_range(start, end, periods=4)
    parts = [core.stats(t[(t.entry_time >= a) & (t.entry_time < b)]) for a, b in zip(edges, edges[1:])]
    s = core.stats(t)
    ok = (sum(p["return_pct"] > 0 for p in parts) >= 2 and s["return_pct"] > 0
          and s["pf"] >= PF and s["maxdd_pct"] <= DD)
    return {"all": s, "periods": parts, "pass": bool(ok)}


def final(m, frames, cut, research_trades):
    run = lambda d: core.portfolio((lambda a: a[a.entry_time >= cut])(
        core.all_trades(m, frames, core.COST_HARD, delay=d)), m.STOP, core.COST_HARD)
    t, late = run(0), run(1)
    s, sl = core.stats(t), core.stats(late)
    trimmed = core.stats(t.drop(t.pnl.nlargest(3).index)) if len(t) > 3 else core.stats(t.iloc[:0])
    gates = {"profit factor": s["pf"] >= PF, "drawdown": s["maxdd_pct"] <= DD,
             "120 trades overall": research_trades + s["trades"] >= N_ALL,
             "30 hidden trades": s["trades"] >= N_HIDDEN,
             "one candle late": sl["return_pct"] > 0, "without 3 best": trimmed["return_pct"] > 0}
    return {"hidden": s, "one_candle_late": sl, "without_3_best": trimmed,
            "failed_gates": [k for k, v in gates.items() if not v], "pass": all(gates.values())}


def rows(path):
    return list(csv.DictReader(open(path))) if path.exists() else []


def append(path, row):
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, row)
        if new: w.writeheader()
        w.writerow(row)


if __name__ == "__main__":
    core.stop_if_flag()
    last, idea = "--final" in sys.argv, sys.argv[-1]
    core.check_lock(idea)
    m = core.load_strategy(idea)
    done = [r for r in rows(core.ROOT / "reports/trials.csv") if r["idea"] == idea and r["result"] == "pass"]
    stages = {r["stage"] for r in done}
    fr = {c: core.load_research(c) for c in core.COINS}
    start, cut = pd.Timestamp("2020-01-01", tz="UTC"), core.cutoff()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if not last:
        if "fake twins" not in stages: sys.exit("Strategy Lab has not been passed.")
        r = research(m, fr, start, cut)
        core.log_trial(idea, "backtest research", "pass" if r["pass"] else "fail", r)
        if not r["pass"]: core.bury(idea, "backtest, first 75%", r)
    else:
        if "backtest research" not in stages: sys.exit("Research periods have not been passed.")
        if any(x["idea"] == idea for x in rows(READS)): sys.exit("Hidden data already used for this idea.")
        n = research(m, fr, start, cut)["all"]["trades"]
        append(READS, {"idea": idea, "read_utc": now, "rules_sha256": core.file_hash(idea)})
        full = {}
        for c in core.COINS:
            (k1, f1), (k2, f2) = (core._read(core.ROOT / "data" / d, c) for d in ("research", "holdout"))
            full[c] = core.frame(pd.concat([k1, k2]), pd.concat([f1, f2]))
        r = final(m, full, cut, n)
        core.log_trial(idea, "hidden 25%", "pass" if r["pass"] else "fail", r)
        if r["pass"]:
            append(WINNERS, {"idea": idea, "family": m.FAMILY, "passed_utc": now,
                             "rules_sha256": core.file_hash(idea), "approved": "no", "approved_utc": ""})
        else:
            core.bury(idea, "hidden 25%", r)
    print(idea, r)

import json, subprocess, sys
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / d) for d in ("backtest", "risk", "engine", "data")]
import core, lab, napkin, risk_wall as rw, paper_engine as pe, scan
import backtest as bt

HOUR = 3_600_000


# ---------------------------------------------------------------- risk wall: each limit refuses
def acct(**k):
    return {"equity": 10000, "peak": 10000, "day_start": 10000, "week_start": 10000, "open": [], **k}


def order(risk=0.005, **k):
    o = {"id": "x", "idea": "i", "side": 1, "entry": 100.0, "stop": 95.0, "cost_pct": 0.0007, "family": "A",
         "spread": 1e-4, "spread_median": 1e-4, **k}
    o.setdefault("qty", rw.size(10000, risk, o["entry"], o["stop"], o["cost_pct"]))
    return o


def pos(family, risk, notional=100): return {"family": family, "risk": risk, "notional": notional}


def test_good_order_passes_and_loses_half_percent_at_stop(tmp_path):
    o = order()
    assert rw.check(o, acct(), tmp_path) == (True, [])
    assert o["qty"] * (5 + 2 * .0007 * 100) == pytest.approx(50)


@pytest.mark.parametrize("o,a,word", [
    (order(0.006), acct(), "more than 0.5%"),
    (order(0.003), acct(open=[pos("A", 30)]), "same behavior"),           # two strategies, one behavior
    (order(0.005), acct(open=[pos(f, 40) for f in "BCD"]), "1.5%"),
    (order(0.001), acct(open=[pos(f, 10) for f in "BCDE"]), "4 trades"),
    (order(0.001), acct(open=[pos("B", 10, 9900)]), "borrowed"),
    (order(0.001), acct(day_start=10101.1), "daily lock"),
    (order(0.001), acct(week_start=10256.5), "weekly lock"),
    (order(0.001), acct(peak=10526.4), "5% below"),
    (order(0.001, spread=3.1e-4), acct(), "spread above"),
    (order(0.001, spread_median=None), acct(), "missing"),
    (order(0.001, stop=101.0, qty=1), acct(), "no valid stop"),
])
def test_each_limit_refuses(tmp_path, o, a, word):
    ok, why = rw.check(o, a, tmp_path)
    assert not ok and any(word in w for w in why)
    assert json.loads((tmp_path / "reports/risk.log").read_text())["idea"] == "i"


def test_drawdown_creates_stop_flag_which_then_blocks(tmp_path):
    assert rw.guard(acct(peak=10527), tmp_path) and (tmp_path / "STOP.flag").exists()
    assert "STOP.flag exists" in rw.check(order(0.001), acct(), tmp_path)[1]


# ---------------------------------------------------------------- simulator
def table(opens, **cols):
    i = pd.date_range("2024-01-01", periods=len(opens), freq="h", tz="UTC")
    o = np.array(opens, float)
    return pd.DataFrame({"open": o, "high": o, "low": o, "close": o, "quote_volume": 1.0, "volume": 1.0,
                         "funding": np.nan, **cols}, index=i)


def one(df, side=1, at=1, **k):
    s = pd.Series(0, index=df.index); s.iloc[at] = side
    return core.simulate(df, s, k.pop("stop", .1), k.pop("hold", 3), k.pop("cost", .001), **k)


def test_enters_next_open_exits_on_time_and_pays():
    t = one(table([100, 100, 200, 205, 207, 210, 1])).iloc[0]
    assert (t.entry, t.exit, t.why) == (200, 210, "time") and t.net == pytest.approx(.05 - .002)


def test_stop_and_gap_fill_worse():
    d = table([100] * 8); d.iloc[3, d.columns.get_loc("low")] = 85
    assert one(d).iloc[0].exit == 90
    d = table([100, 100, 100, 80, 80, 80, 80])
    assert one(d).iloc[0].exit == 80
    assert one(table([100, 100, 100, 120, 1, 1, 1]), side=-1).iloc[0].exit == 120


def test_funding_sign_and_delay():
    f = np.full(8, np.nan); f[2], f[3] = .5, .01       # paid at the entry instant: not ours
    d = table([100] * 8, funding=f)
    assert one(d, cost=0).iloc[0].net == pytest.approx(-.01)
    assert one(d, side=-1, cost=0).iloc[0].net == pytest.approx(.01)
    assert one(d, delay=1).iloc[0].entry_time == d.index[3]


def test_hole_in_data_is_not_traded():
    d = table([100] * 8); d.iloc[3] = np.nan
    assert one(d).empty


def test_portfolio_shares_family_cap():
    i = pd.date_range("2024-01-01", periods=5, freq="h", tz="UTC")
    t = pd.DataFrame({"entry_time": [i[0], i[0], i[1], i[3]], "exit_time": [i[2], i[2], i[4], i[4]], "net": -.0514})
    p = core.portfolio(t, .05, .0007)
    assert len(p) == 3                                  # third signal finds the cap used up
    assert p.pnl.iloc[:2].sum() == pytest.approx(-.005) and p.pnl.iloc[2] == pytest.approx(-.005)


# ---------------------------------------------------------------- triggers and lab
IDEAS = [p.stem for p in (ROOT / "ideas/triggers").glob("*.py")]


@pytest.mark.parametrize("idea", IDEAS)
def test_triggers_never_use_future_data(idea):
    fr = {c: core.load_research(c).iloc[:20000] for c in core.COINS}
    assert lab.no_future_data(napkin.trigger(idea), fr, cuts=3) == 0


def noise(seed, n=24 * 900):
    r = np.random.default_rng(seed).normal(0, .004, n)
    return 100 * np.exp(np.cumsum(r))


class Fake:
    HOLD, STOP = 24, .2
    def __init__(s, times): s.times = times
    def signals(s, df, coin=None):
        x = pd.Series(0, index=df.index); x[x.index.intersection(s.times)] = 1
        return x


def planted(edge):
    out, times = {}, pd.date_range("2024-02-01", periods=100, freq="7D", tz="UTC")
    for k, c in enumerate(core.COINS):
        p = pd.Series(noise(k), index=pd.date_range("2024-01-01", periods=24 * 900, freq="h", tz="UTC"))
        for t in times:
            p[t + pd.Timedelta(hours=13):] *= 1 + (edge if c != "BTCUSDT" else 0)
        d = table(p.to_numpy()); d.index = p.index
        out[c] = d
    return Fake(times), out


def test_lab_and_napkin_find_a_planted_effect_and_reject_noise():
    m, fr = planted(.05)
    assert lab.lab(m, fr)["pass"] and napkin.napkin(m, fr)["pass"]
    m, fr = planted(0)
    assert not lab.lab(m, fr)["pass"]


def test_twins_never_overlap_real_events():
    i = pd.date_range("2024-01-01", periods=300, freq="h", tz="UTC")
    s = pd.Series(0, index=i); s.iloc[[50, 84, 200]] = 1
    tw = np.flatnonzero(lab.shifted(s, 24, 24))
    assert list(tw) == [108, 224]                       # 74 is discarded: it overlaps the event at 84


def test_final_gate_needs_enough_trades():
    m, fr = planted(.05)
    r = bt.final(m, fr, pd.Timestamp("2025-09-01", tz="UTC"), 0)
    assert 30 <= r["hidden"]["trades"] < 120 and r["failed_gates"] == ["120 trades overall"]


# ---------------------------------------------------------------- engine
T0 = int(pd.Timestamp("2024-03-04 10:00", tz="UTC").timestamp() * 1000)


class FakeFeed:
    def __init__(s): s.t, s.price, s.age, s.dip = T0 + 5000, 100.0, 1000, {}
    def now(s): return s.t
    def quote(s, coin): return s.price * .9999, s.price * 1.0001, s.t - s.age
    def candles(s, coin, start=None, interval="1h"):
        step = HOUR if interval == "1h" else 60_000
        first = (start or s.t - 400 * HOUR) // step * step
        ms = np.arange(first, s.t + 1, step)
        d = pd.DataFrame({"ms": ms, "open": s.price, "high": s.price, "low": s.price, "close": s.price,
                          "volume": 1.0, "close_ms": ms + step - 1, "quote_volume": 1.0})
        for when, low in s.dip.items(): d.loc[d.ms == when, "low"] = low
        d["time"] = pd.to_datetime(d.ms, unit="ms", utc=True)
        return d


def strat(family="A", hold=24, at=T0 - HOUR):
    def signals(df, coin=None):
        return pd.Series(((df.ms == at) & (coin == "BTCUSDT")).astype(int).to_numpy(), index=df.index)
    return NS(FAMILY=family, STOP=.05, HOLD=hold, SETTINGS={}, signals=signals)


def engine(tmp_path, feed, strategies=None):
    e = pe.Engine(feed, tmp_path, strategies if strategies is not None else [("a", strat())])
    for c in core.COINS:
        e.s["spreads"].setdefault(c, [[T0 - k * HOUR, 2e-4] for k in range(30, 0, -1)])
    return e


def test_trade_survives_restart_without_duplicates(tmp_path):
    f = FakeFeed(); e = engine(tmp_path, f); e.step()
    assert len(e.open_()) == 1 and e.open_()[0]["risk"] == pytest.approx(50, abs=.01)
    e2 = engine(tmp_path, f); e2.step(); e2.step()
    assert len(e2.s["orders"]) == 1
    assert len((tmp_path / "reports/paper_trades.csv").read_text().splitlines()) == 2


def test_stop_hit_during_downtime_is_found_after_restart(tmp_path):
    f = FakeFeed(); engine(tmp_path, f).step()
    f.dip[T0 + 30 * 60_000] = 90; f.t += 3 * HOUR
    e = engine(tmp_path, f); e.step()
    o, = e.s["orders"].values()
    assert o["why"] == "stop" and e.s["equity"] == pytest.approx(9950, abs=.1)


def test_timed_exit(tmp_path):
    f = FakeFeed(); e = engine(tmp_path, f, [("a", strat(hold=2))]); e.step()
    f.t = T0 + 2 * HOUR + 5000; e.step()
    assert [o["why"] for o in e.s["orders"].values()] == ["time"]


def test_old_price_blocks_entry_and_trade_stays_imaginary(tmp_path):
    f = FakeFeed(); f.age = 61_000; e = engine(tmp_path, f); e.step()
    o, = e.s["orders"].values()
    assert not o["taken"] and "60 seconds" in o["reason"]
    f.price = 50; f.t += 25 * HOUR; f.age = 0; e.step()
    assert o["exit_ms"] and e.s["equity"] == 10000
    assert "60 seconds" in (tmp_path / "reports/skipped.csv").read_text()


def test_expired_signal_is_imagined_at_its_own_hour(tmp_path):
    f = FakeFeed(); f.t = T0 + 20 * 60_000; e = engine(tmp_path, f); e.step()
    o, = e.s["orders"].values()
    assert not o["taken"] and "expired" in o["reason"] and o["entry_ms"] == T0


def test_stop_flag_blocks_entries_but_exits_continue(tmp_path):
    f = FakeFeed(); e = engine(tmp_path, f, [("a", strat()), ("b", strat("B", at=T0))]); e.step()
    (tmp_path / "STOP.flag").write_text("x")
    f.t = T0 + HOUR + 5000; f.dip[T0 + 40 * 60_000] = 90; e.step()
    by = {o["idea"]: o for o in e.s["orders"].values()}
    assert by["a"]["why"] == "stop" and not by["b"]["taken"] and "STOP.flag" in by["b"]["reason"]


def test_two_strategies_same_behavior_share_one_limit(tmp_path):
    e = engine(tmp_path, FakeFeed(), [("a", strat()), ("b", strat())]); e.step()
    assert len(e.open_()) == 1 and len(e.open_(False)) == 1
    assert "same behavior" in e.open_(False)[0]["reason"]


def test_twenty_bad_trades_pause_strategy(tmp_path):
    e = engine(tmp_path, FakeFeed())
    for n in range(20):
        e.s["orders"][str(n)] = {"taken": True, "idea": "a", "exit_ms": n + 1, "moved_as_predicted": n < 9, "net_pct": -.1}
    e.review("a")
    assert "a" in e.s["paused"]


# ---------------------------------------------------------------- scanner and locks
def test_scanner_skips_old_data_and_sees_round_break():
    now = pd.Timestamp("2024-01-01 12:00", tz="UTC"); ms = int(now.timestamp() * 1000)
    h1 = [[0, 1, 1, 1, 1, 12.0]] * 200
    m5 = [[ms - 300_000 * (30 - i), 99_500, 99_600, 99_400, 99_500, 1.0] for i in range(30)]
    m5[-1][2] = 100_100
    assert scan.look(h1, m5, now)["round_number_broken"] == [100000.0]
    assert "old" in scan.look(h1, m5, now + pd.Timedelta(minutes=11))["skipped"]


@pytest.mark.parametrize("tool,inp,blocked", [
    ("Read", {"file_path": "/x/data/holdout/BTCUSDT_1h.csv"}, 1), ("Bash", {"command": "head data/holdout/a.csv"}, 1),
    ("Bash", {"command": "python3 backtest/backtest.py --final a-b"}, 0),
    ("Bash", {"command": "python3 backtest/backtest.py --final a; python3 backtest/backtest.py --final b"}, 1),
    ("Bash", {"command": "rm STOP.flag"}, 1), ("Bash", {"command": "ls STOP.flag"}, 0),
    ("Edit", {"file_path": "/x/risk/risk_wall.py"}, 1), ("Bash", {"command": "sed -i s/1/2/ risk/risk_wall.py"}, 1),
    ("Bash", {"command": "cat risk/risk_wall.py"}, 0), ("Read", {"file_path": "/x/.env"}, 1),
    ("Edit", {"file_path": "/x/ideas/inbox.md"}, 0), ("Write", {"file_path": "/x/.claude/settings.json"}, 1),
])
def test_locks(tool, inp, blocked):
    r = subprocess.run([sys.executable, str(ROOT / ".claude/hooks/guard.py")], text=True, capture_output=True,
                       input=json.dumps({"tool_name": tool, "tool_input": inp}))
    assert r.returncode == (2 if blocked else 0), r.stderr

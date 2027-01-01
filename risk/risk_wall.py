"""The risk wall. Plain Python, no AI. Every paper entry must pass `check`.
It can only refuse. Stops and timed exits never go through here, so they always work."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PER_TRADE = 0.005        # 0.5% of the account
PER_FAMILY = 0.005       # same behavior shares 0.5%
ALL_OPEN = 0.015         # all open trades together 1.5%
MAX_OPEN = 4
DAY_LOCK = -0.01         # UTC day
WEEK_LOCK = -0.025       # UTC week, from Monday
DRAWDOWN = 0.05          # from the account's peak -> STOP.flag
SPREAD_MULTIPLE = 3      # versus its 7-day median
EPS = 1e-9


def size(equity, risk_pct, entry, stop, cost_pct):
    """Units to buy so that hitting the stop, costs included, loses `risk_pct` of the account."""
    per_unit = abs(entry - stop) + 2 * cost_pct * entry
    return equity * risk_pct / per_unit


def refusals(order, acct, flag):
    """order: risk_pct, qty, entry, stop, cost_pct, side, family, spread, spread_median
    acct: equity, peak, day_start, week_start, open=[{family, risk, notional}]"""
    eq, open_ = acct["equity"], acct["open"]
    no = []
    if flag:
        no.append("STOP.flag exists")
    if eq <= acct["peak"] * (1 - DRAWDOWN) + EPS:
        no.append("account 5% below its peak")
    if eq / acct["day_start"] - 1 <= DAY_LOCK + EPS:
        no.append("daily lock: lost 1% today")
    if eq / acct["week_start"] - 1 <= WEEK_LOCK + EPS:
        no.append("weekly lock: lost 2.5% this week")
    if not order["stop"] or (order["entry"] - order["stop"]) * order["side"] <= 0:
        no.append("no valid stop attached")
        return no
    real = order["qty"] * (abs(order["entry"] - order["stop"]) + 2 * order["cost_pct"] * order["entry"])
    if order["qty"] <= 0:
        no.append("same behavior already uses its 0.5%")
    if real > eq * PER_TRADE + EPS * eq:
        no.append("trade risks more than 0.5%")
    if real + sum(p["risk"] for p in open_ if p["family"] == order["family"]) > eq * (PER_FAMILY + EPS):
        no.append("same behavior would risk more than 0.5%")
    if real + sum(p["risk"] for p in open_) > eq * (ALL_OPEN + EPS):
        no.append("all open trades would risk more than 1.5%")
    if len(open_) >= MAX_OPEN:
        no.append("4 trades already open")
    if order["qty"] * order["entry"] + sum(p["notional"] for p in open_) > eq * (1 + EPS):
        no.append("would need borrowed money")
    if order.get("spread_median") is None:
        no.append("spread history missing")
    elif order["spread"] > SPREAD_MULTIPLE * order["spread_median"] + 1e-12:
        no.append("spread above 3x its 7-day median")
    return no


def guard(acct, root=ROOT):
    """Creates STOP.flag at a 5% drawdown. Nothing in this project deletes it."""
    flag = Path(root) / "STOP.flag"
    if acct["equity"] <= acct["peak"] * (1 - DRAWDOWN) + EPS and not flag.exists():
        flag.write_text(f"{datetime.now(timezone.utc).isoformat()} account 5% below its peak\n")
    return flag.exists()


def check(order, acct, root=ROOT):
    """True = may open. Every refusal is appended to reports/risk.log with its idea."""
    no = refusals(order, acct, guard(acct, root))
    if no:
        log = Path(root) / "reports/risk.log"
        log.parent.mkdir(exist_ok=True)
        with open(log, "a") as f:
            f.write(json.dumps({"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                "order": order.get("id"), "idea": order.get("idea"), "refused": no}) + "\n")
    return not no, no

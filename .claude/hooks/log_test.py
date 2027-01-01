"""PostToolUse hook: notes every completed test command in reports/tool_log.csv."""
import csv, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

d = json.load(sys.stdin)
cmd = str(d.get("tool_input", {}).get("command") or "")
m = re.findall(r"(?:backtest/)?(napkin|lab|backtest)\.py\s+([\w -]+)", cmd)
if m:
    root = Path(__file__).resolve().parents[2]
    with open(root / "reports/tool_log.csv", "a", newline="") as f:
        w = csv.writer(f)
        for prog, args in m:
            w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), prog, args.strip()])

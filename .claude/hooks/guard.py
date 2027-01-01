"""PreToolUse hook: exit 2 blocks the call. Stops accidents and shortcuts; it is not a vault."""
import json, re, sys

d = json.load(sys.stdin)
tool, i = d.get("tool_name", ""), d.get("tool_input", {})
path = str(i.get("file_path") or i.get("path") or i.get("notebook_path") or "")
cmd = str(i.get("command") or "")
text = " ".join([path, cmd, str(i.get("glob") or ""), str(i.get("pattern") or "") if tool == "Glob" else ""])


def no(why):
    print("BLOCKED: " + why, file=sys.stderr)
    sys.exit(2)


CHANGES = r"(\brm\b|\bmv\b|\bcp\b|\btee\b|\bdd\b|\btruncate\b|\bunlink\b|\bchmod\b|\bsed\b[^|;]*-i|\bperl\b|>|" \
          r"\bpatch\b|\bgit\s+(checkout|restore|reset|clean|stash|apply|rm|mv)\b|python3?\s+-|unlink|write_text|remove|-delete)"
if re.search(r"(^|[\s/'\"=])\.env\b", text):
    no(".env is private")
if "holdout" in text and "holdout_reads" not in text:
    no("hidden data opens only through: python3 backtest/backtest.py --final <id>")
if re.search(r"backtest\.py\s+--final", cmd) and not re.fullmatch(
        r"\s*python3 backtest/backtest\.py --final [\w-]+\s*", cmd):
    no("run the final test alone, exactly as: python3 backtest/backtest.py --final <id>")
if tool in ("Edit", "Write", "NotebookEdit"):
    if re.search(r"(^|/)risk/", path): no("only the owner changes risk limits")
    if path.endswith("STOP.flag"): no("only the owner clears STOP.flag")
    if re.search(r"(^|/)\.claude/(settings|hooks)", path): no("only the owner changes the locks")
if cmd and re.search(CHANGES, cmd):
    if re.search(r"(^|[\s/'\"=])risk/", cmd): no("only the owner changes risk limits")
    if "STOP.flag" in cmd: no("only the owner clears STOP.flag")
    if re.search(r"\.claude/(settings|hooks)", cmd): no("only the owner changes the locks")

"""panic-hour-long. Rules locked before the fake-twin test (see strategies/locks.json).
Buy the hour after a violent sell-off on huge volume; leave after 24 hours or at a 5% loss.
Volume plus drop is a STAND-IN for liquidations, not a liquidation feed."""
ID, FAMILY = "panic-hour-long", "forced-selling-rebound"
STOP, HOLD = 0.05, 24
SETTINGS = {"hour_drop": -0.03, "volume_multiple": 5.0, "quiet_hours": 48}


def signals(df, coin=None):
    """+1 on the candle whose close gives the signal. Entry is the next candle's open."""
    usual = df.quote_volume.shift(1).rolling(168, min_periods=168).median()
    raw = (df.close / df.open - 1 <= SETTINGS["hour_drop"]) & (df.quote_volume >= SETTINGS["volume_multiple"] * usual)
    n = SETTINGS["quiet_hours"]
    full = (df.close.notna() & df.open.notna() & usual.notna()).astype(int).shift(1).rolling(n, min_periods=n).sum().eq(n)
    quiet = raw.astype(int).shift(1).rolling(n, min_periods=n).sum().eq(0)
    return (raw & quiet & full).astype(int)

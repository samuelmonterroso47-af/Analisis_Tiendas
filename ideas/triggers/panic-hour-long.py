"""Card: ideas/inbox.md. Buy after a violent hour on huge volume (STAND-IN for liquidations)."""
HOLD = 24
SETTINGS = {"hour_drop": -0.03, "volume_multiple": 5.0, "quiet_hours": 48}


def signals(df, coin=None):
    usual = df.quote_volume.shift(1).rolling(168, min_periods=168).median()
    raw = (df.close / df.open - 1 <= SETTINGS["hour_drop"]) & (df.quote_volume >= SETTINGS["volume_multiple"] * usual)
    n = SETTINGS["quiet_hours"]
    full = (df.close.notna() & df.open.notna() & usual.notna()).astype(int).shift(1).rolling(n, min_periods=n).sum().eq(n)
    quiet = raw.astype(int).shift(1).rolling(n, min_periods=n).sum().eq(0)
    return (raw & quiet & full).astype(int)

"""Card: ideas/inbox.md. Recent shorts trapped: first close above the 3-day high after a two-week fall."""
HOLD = 24
SETTINGS = {"window_hours": 72, "trend_hours": 336, "trend_drop": -0.08}


def signals(df, coin=None):
    n, k = SETTINGS["window_hours"], SETTINGS["trend_hours"]
    top = df.high.shift(1).rolling(n, min_periods=n).max()
    past = df.close.shift(k)
    raw = (df.close > top) & (df.close / past - 1 <= SETTINGS["trend_drop"])
    known = (df.close.notna() & top.notna() & past.notna()).astype(int)
    full = known.shift(1).rolling(n, min_periods=n).sum().eq(n)
    quiet = raw.astype(int).shift(1).rolling(n, min_periods=n).sum().eq(0)
    return (raw & quiet & full).astype(int)

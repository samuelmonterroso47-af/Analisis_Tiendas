"""Card: ideas/inbox.md. Stop run through a round number that closes back inside."""
import numpy as np
import pandas as pd
HOLD = 24
SETTINGS = {"poke": 0.005, "quiet_hours": 48}


def signals(df, coin=None):
    p = df.close.shift(1)
    k = 10.0 ** np.floor(np.log10(p) + 1e-12)
    step = k * np.where(p / k < 5, 0.1, 0.5)
    q = (p / step).round(9)                      # avoids rounding errors at exact multiples
    down, up = (np.ceil(q) - 1) * step, (np.floor(q) + 1) * step
    n = SETTINGS["quiet_hours"]
    low = df.low.shift(1).rolling(n, min_periods=n).min()
    high = df.high.shift(1).rolling(n, min_periods=n).max()
    long_ = (df.low <= down * (1 - SETTINGS["poke"])) & (df.close > down) & (low > down)
    short = (df.high >= up * (1 + SETTINGS["poke"])) & (df.close < up) & (high < up)
    return long_.astype(int) - short.astype(int)     # both at once cancel out

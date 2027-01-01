"""Card: ideas/inbox.md. Crowded longs paying high funding while already losing."""
import pandas as pd
HOLD = 24
SETTINGS = {"funding_min": 0.0003, "drop_24h": -0.02, "quiet_payments": 9}


def signals(df, coin=None):
    pay = df.funding.dropna().index
    raw = (df.funding >= SETTINGS["funding_min"]) & (df.close / df.close.shift(24) - 1 <= SETTINGS["drop_24h"])
    raw = raw.reindex(pay)
    n = SETTINGS["quiet_payments"]
    quiet = raw.astype(float).shift(1).rolling(n, min_periods=n).sum().eq(0)
    return (-(raw & quiet).astype(int)).reindex(df.index, fill_value=0)

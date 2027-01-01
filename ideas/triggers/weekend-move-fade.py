"""Card: ideas/inbox.md. Fade a big Friday-night to Sunday-night move."""
import numpy as np
import pandas as pd
HOLD = 24
SETTINGS = {"move_min": 0.04}


def signals(df, coin=None):
    m = df.close / df.close.shift(48) - 1
    sunday = (df.index.dayofweek == 6) & (df.index.hour == 21)
    hit = sunday & (m.abs() >= SETTINGS["move_min"] - 1e-12)
    return pd.Series(np.where(hit, -np.sign(m), 0), index=df.index)

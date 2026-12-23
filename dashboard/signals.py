import numpy as np
import pandas as pd
import requests

URL = "https://data-api.binance.vision/api/v3/klines"


def get_candles(symbol, interval):
    r = requests.get(URL, params={"symbol": symbol, "interval": interval, "limit": 1000}, timeout=10)
    r.raise_for_status()
    df = pd.DataFrame([row[:7] for row in r.json()],
                      columns=["time", "open", "high", "low", "close", "volume", "close_time"]).astype(float)
    # صرف مکمل کینڈلز، تاکہ سگنل بعد میں نہ بدلے
    df = df[df.close_time < pd.Timestamp.now(tz="UTC").timestamp() * 1000].copy()
    df["time"] = pd.to_datetime(df.time, unit="ms")
    return df.reset_index(drop=True)


def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def analyse(df):
    d = df.copy()
    c, h, l = d.close, d.high, d.low
    d["ema9"], d["ema21"] = ema(c, 9), ema(c, 21)

    diff = c.diff()
    up = diff.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    down = (-diff.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    d["rsi"] = 100 - 100 / (1 + up / down)

    macd = ema(c, 12) - ema(c, 26)
    hist = macd - ema(macd, 9)

    day = d.time.dt.date
    typical = (h + l + c) / 3
    d["vwap"] = (typical * d.volume).groupby(day).cumsum() / d.volume.groupby(day).cumsum()

    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    d["atr"] = tr.ewm(alpha=1 / 14, adjust=False).mean()

    # سوئنگ 3 کینڈل بعد کنفرم ہوتا ہے
    swing_high = h.shift(3).where(h.shift(3) == h.rolling(7).max()).ffill()
    swing_low = l.shift(3).where(l.shift(3) == l.rolling(7).min()).ffill()

    votes = {
        "EMA 9/21": np.sign(d.ema9 - d.ema21),
        "RSI": np.sign(d.rsi - 50),
        "MACD": np.sign(hist),
        "VWAP": np.sign(c - d.vwap),
        "BOS": (c > swing_high).astype(int) - (c < swing_low).astype(int),
        "Fair value gap": (l > h.shift(2)).astype(int) - (h < l.shift(2)).astype(int),
        "Liquidity sweep": ((l < swing_low) & (c > swing_low)).astype(int)
                           - ((h > swing_high) & (c < swing_high)).astype(int),
    }
    for name, v in votes.items():
        d[name] = v
    d["score"] = sum(votes.values())
    return d, list(votes)


def direction(score, need):
    return np.where(score >= need, 1, np.where(score <= -need, -1, 0))


def backtest(d, need):
    """سگنل کے بعد والی کینڈل صحیح سمت میں گئی یا نہیں۔ فیس شامل نہیں۔"""
    side = pd.Series(direction(d.score, need), index=d.index)
    move = d.close.shift(-1) - d.close
    used = (side != 0) & move.notna() & (d.index > 50)
    trades = int(used.sum())
    wins = int((side[used] * move[used] > 0).sum())
    return trades, (100 * wins / trades if trades else 0.0)

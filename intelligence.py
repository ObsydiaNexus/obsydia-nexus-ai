import numpy as np
import pandas as pd


def analyze_intelligence(data):

    if data is None or data.empty or len(data) < 20:
        return None

    close = data["Close"].dropna()

    if len(close) < 20:
        return None

    price = float(close.iloc[-1])

    ma7 = float(close.rolling(7).mean().iloc[-1])
    ma20 = float(close.rolling(20).mean().iloc[-1])

    change = float(
        (close.iloc[-1] / close.iloc[-2] - 1) * 100
    )

    volatility = float(
        close.pct_change().rolling(7).std().iloc[-1] * 100
    )

    if ma7 > ma20:
        trend = "Haussière"
    elif ma7 < ma20:
        trend = "Baissière"
    else:
        trend = "Neutre"

    if change < -3:
        warning = "Alerte de baisse"
    elif volatility > 4:
        warning = "Volatilité élevée"
    else:
        warning = "Situation stable"

    if trend == "Haussière" and warning == "Situation stable":
        signal = "Marché favorable"
    elif trend == "Baissière":
        signal = "Prudence"
    else:
        signal = "Surveillance nécessaire"

    return {
        "price": round(price, 4),
        "trend": trend,
        "daily_change": round(change, 2),
        "volatility": round(volatility, 2),
        "warning": warning,
        "signal": signal
    }
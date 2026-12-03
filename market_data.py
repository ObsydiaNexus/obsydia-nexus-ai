import yfinance as yf
import pandas as pd
import streamlit as st
import requests
from datetime import datetime, timezone

ASSETS = {
    "Bitcoin": "BTC-USD",
    "Ethereum": "ETH-USD",
    "Solana": "SOL-USD",
    "BNB": "BNB-USD",
    "XRP": "XRP-USD"
}

BINANCE_ASSETS = {
    "Bitcoin": "BTCUSDT",
    "Ethereum": "ETHUSDT",
    "Solana": "SOLUSDT",
    "BNB": "BNBUSDT",
    "XRP": "XRPUSDT"
}

@st.cache_data(ttl=300)
def get_market_data(asset, period="3mo", interval="1d"):

    if asset not in ASSETS:
        return None

    try:
        ticker = yf.Ticker(ASSETS[asset])

        data = ticker.history(
            period=period,
            interval=interval
        )

        if data.empty:
            return None

        return data

    except Exception:
        return None
        
        @st.cache_data(ttl=60)
def get_live_market_data(asset):

    if asset not in BINANCE_ASSETS:
        return None

    symbol = BINANCE_ASSETS[asset]

    url = (
        "https://api.binance.com/api/v3/ticker/24hr"
        f"?symbol={symbol}"
    )

    try:
        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

        return {
            "asset": asset,
            "symbol": symbol,
            "price": float(data["lastPrice"]),
            "daily_change": float(data["priceChangePercent"]),
            "volume": float(data["volume"]),
            "quote_volume": float(data["quoteVolume"]),
            "high_24h": float(data["highPrice"]),
            "low_24h": float(data["lowPrice"]),
            "trades": int(data["count"]),
            "source": "Binance",
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

    except Exception:
        return None
        
        def analyze_market(data):

    if data is None or len(data) < 20:
        return None

    close = data["Close"].dropna()

    if len(close) < 20:
        return None

    variation = (
        close.iloc[-1] / close.iloc[-2] - 1
    ) * 100

    variation_7d = (
        close.iloc[-1] / close.iloc[-8] - 1
    ) * 100

    variation_30d = (
        close.iloc[-1] / close.iloc[-30] - 1
    ) * 100 if len(close) >= 30 else None

    volatility = close.pct_change().std() * 100

    average_20 = close.rolling(20).mean().iloc[-1]

    average_50 = (
        close.rolling(50).mean().iloc[-1]
        if len(close) >= 50
        else None
    )

    current_price = close.iloc[-1]

    if current_price > average_20:
        trend = "HAUSSIÈRE"
    else:
        trend = "BAISSIÈRE"

    return {
        "price": round(float(current_price), 4),
        "daily_change": round(float(variation), 2),
        "weekly_change": round(float(variation_7d), 2),
        "monthly_change": (
            round(float(variation_30d), 2)
            if variation_30d is not None
            else None
        ),
        "volatility": round(float(volatility), 2),
        "trend": trend,
        "average_20": round(float(average_20), 4),
        "average_50": (
            round(float(average_50), 4)
            if average_50 is not None
            else None
        )
    }
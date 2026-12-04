import yfinance as yf
import pandas as pd
import streamlit as st
import requests
from datetime import datetime, timezone, timedelta

ASSETS = {
    "Bitcoin": "BTC-USD",
    "Ethereum": "ETH-USD",
    "Solana": "SOL-USD",
    "BNB": "BNB-USD",
    "XRP": "XRP-USD",
    "Cardano": "ADA-USD",
    "Dogecoin": "DOGE-USD",
    "Polkadot": "DOT-USD",
    "Avalanche": "AVAX-USD",
    "Chainlink": "LINK-USD",
    "Litecoin": "LTC-USD",
    "Bitcoin Cash": "BCH-USD",
    "TRON": "TRX-USD",
    "Stellar": "XLM-USD",
    "SUI": "SUI-USD"
}

COINBASE_ASSETS = {
    "Bitcoin": "BTC-USD",
    "Ethereum": "ETH-USD",
    "Solana": "SOL-USD",
    "XRP": "XRP-USD",
    "Dogecoin": "DOGE-USD",
    "Cardano": "ADA-USD",
    "Avalanche": "AVAX-USD",
    "Chainlink": "LINK-USD",
    "Litecoin": "LTC-USD",
    "Bitcoin Cash": "BCH-USD",
    "Stellar": "XLM-USD"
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

    if asset not in COINBASE_ASSETS:
        return None

    symbol = COINBASE_ASSETS[asset]

    url = (
        f"https://api.exchange.coinbase.com"
        f"/products/{symbol}/stats"
    )

    try:
        response = requests.get(
            url,
            timeout=10,
            headers={"Accept": "application/json"}
        )

        response.raise_for_status()
        data = response.json()

        price = float(data["last"])
        opening = float(data["open"])

        daily_change = (
            ((price / opening) - 1) * 100
            if opening > 0 else 0
        )

        return {
            "asset": asset,
            "symbol": symbol,
            "price": price,
            "daily_change": daily_change,
            "volume": float(data["volume"]),
            "quote_volume": None,
            "high_24h": float(data["high"]),
            "low_24h": float(data["low"]),
            "trades": None,
            "source": "Coinbase",
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

    except Exception:
        try:
            fallback_url = (
                f"https://api.coinbase.com/v2/prices/"
                f"{symbol}/spot"
            )

            response = requests.get(
                fallback_url,
                timeout=10
            )

            response.raise_for_status()
            data = response.json()["data"]

            price = float(data["amount"])

            return {
                "asset": asset,
                "symbol": symbol,
                "price": price,
                "daily_change": None,
                "volume": None,
                "quote_volume": None,
                "high_24h": None,
                "low_24h": None,
                "trades": None,
                "source": "Coinbase",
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
        (close.iloc[-1] / close.iloc[-30] - 1) * 100
        if len(close) >= 30 else None
    )

    volatility = close.pct_change().std() * 100

    average_20 = close.rolling(20).mean().iloc[-1]

    average_50 = (
        close.rolling(50).mean().iloc[-1]
        if len(close) >= 50 else None
    )

    current_price = close.iloc[-1]

    trend = (
        "HAUSSIÈRE"
        if current_price > average_20
        else "BAISSIÈRE"
    )

    return {
        "price": round(float(current_price), 4),
        "daily_change": round(float(variation), 2),
        "weekly_change": round(float(variation_7d), 2),
        "monthly_change": (
            round(float(variation_30d), 2)
            if variation_30d is not None else None
        ),
        "volatility": round(float(volatility), 2),
        "trend": trend,
        "average_20": round(float(average_20), 4),
        "average_50": (
            round(float(average_50), 4)
            if average_50 is not None else None
        )
    }
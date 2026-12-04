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

BINANCE_ASSETS = {
    "Bitcoin": "BTCUSDT",
    "Ethereum": "ETHUSDT",
    "Solana": "SOLUSDT",
    "BNB": "BNBUSDT",
    "XRP": "XRPUSDT",
    "Cardano": "ADAUSDT",
    "Dogecoin": "DOGEUSDT",
    "Polkadot": "DOTUSDT",
    "Avalanche": "AVAXUSDT",
    "Chainlink": "LINKUSDT",
    "Litecoin": "LTCUSDT",
    "Bitcoin Cash": "BCHUSDT",
    "TRON": "TRXUSDT",
    "Stellar": "XLMUSDT",
    "SUI": "SUIUSDT"
}

@st.cache_data(ttl=300)
def get_market_data(asset, period="3mo", interval="1d"):

    if asset not in ASSETS:
        return None

    # PERIODES
    period_days = {
        "5d": 5,
        "1mo": 30,
        "3mo": 90,
        "6mo": 180,
        "1y": 365,
        "2y": 730
    }

    days = period_days.get(period)

    if days is None:
        return None

    # INTERVALLES
    granularity_map = {
        "1d": 86400,
        "1h": 3600,
        "6h": 21600,
        "15m": 900,
        "5m": 300,
        "1m": 60
    }

    granularity = granularity_map.get(interval)

    if granularity is None:
        return None

    # ==================================
    # SOURCE 1 : YAHOO FINANCE
    # ==================================

    try:
        ticker = yf.Ticker(ASSETS[asset])

        data = ticker.history(
            period=period,
            interval=interval
        )

        if data is not None and not data.empty:
            return data

    except Exception:
        pass

    # ==================================
    # SOURCE 2 : COINBASE
    # ==================================

    if asset in COINBASE_ASSETS:

        try:
            symbol = COINBASE_ASSETS[asset]

            end_date = datetime.now(timezone.utc)
            start_date = end_date - timedelta(days=days)

            all_candles = []

            chunk_seconds = granularity * 290
            current_start = start_date

            while current_start < end_date:

                current_end = min(
                    current_start + timedelta(
                        seconds=chunk_seconds
                    ),
                    end_date
                )

                url = (
                    "https://api.exchange.coinbase.com"
                    f"/products/{symbol}/candles"
                )

                params = {
                    "start": current_start.isoformat(),
                    "end": current_end.isoformat(),
                    "granularity": granularity
                }

                response = requests.get(
                    url,
                    params=params,
                    timeout=15,
                    headers={"Accept": "application/json"}
                )

                response.raise_for_status()

                candles = response.json()

                if isinstance(candles, list):
                    all_candles.extend(candles)

                current_start = current_end

            if all_candles:

                data = pd.DataFrame(
                    all_candles,
                    columns=[
                        "Time",
                        "Low",
                        "High",
                        "Open",
                        "Close",
                        "Volume"
                    ]
                )

                data["Time"] = pd.to_datetime(
                    data["Time"],
                    unit="s",
                    utc=True
                )

                data = data.set_index("Time")
                data = data.sort_index()
                data = data[
                    ~data.index.duplicated(keep="last")
                ]

                data = data[
                    ["Open", "High", "Low", "Close", "Volume"]
                ]

                data = data.apply(
                    pd.to_numeric,
                    errors="coerce"
                ).dropna()

                if not data.empty:
                    return data

        except Exception:
            pass

    # ==================================
    # SOURCE 3 : BINANCE
    # ==================================

    if asset in BINANCE_ASSETS:

        try:
            symbol = BINANCE_ASSETS[asset]

            interval_ms = granularity * 1000

            end_time = int(
                datetime.now(timezone.utc).timestamp() * 1000
            )

            start_time = end_time - (
                days * 24 * 60 * 60 * 1000
            )

            current_time = start_time
            all_candles = []

            url = "https://api.binance.com/api/v3/klines"

            while current_time < end_time:

                params = {
                    "symbol": symbol,
                    "interval": interval,
                    "startTime": current_time,
                    "endTime": end_time,
                    "limit": 1000
                }

                response = requests.get(
                    url,
                    params=params,
                    timeout=15
                )

                response.raise_for_status()

                candles = response.json()

                if not candles:
                    break

                all_candles.extend(candles)

                last_time = int(candles[-1][0])

                next_time = last_time + interval_ms

                if next_time <= current_time:
                    break

                current_time = next_time

            if not all_candles:
                return None

            data = pd.DataFrame(
                all_candles,
                columns=[
                    "Time",
                    "Open",
                    "High",
                    "Low",
                    "Close",
                    "Volume",
                    "Close_Time",
                    "Quote_Volume",
                    "Trades",
                    "Buy_Volume",
                    "Buy_Quote_Volume",
                    "Ignore"
                ]
            )

            data["Time"] = pd.to_datetime(
                data["Time"],
                unit="ms",
                utc=True
            )

            data = data.set_index("Time")

            data = data[
                ["Open", "High", "Low", "Close", "Volume"]
            ]

            data = data.apply(
                pd.to_numeric,
                errors="coerce"
            )

            data = data.sort_index()

            data = data[
                ~data.index.duplicated(keep="last")
            ]

            data = data.dropna()

            if not data.empty:
                return data

        except Exception:
            pass

    return None
    if asset not in ASSETS:
        return None

    # SOURCE 1 : YAHOO FINANCE
    try:
        ticker = yf.Ticker(ASSETS[asset])

        data = ticker.history(
            period=period,
            interval=interval
        )

        if data is not None and not data.empty:
            return data

    except Exception:
        pass

    # SOURCE 2 : COINBASE
    if asset not in COINBASE_ASSETS:
        return None

    granularity_map = {
        "1d": 86400,
        "1h": 3600,
        "6h": 21600,
        "15m": 900,
        "5m": 300,
        "1m": 60
    }

    granularity = granularity_map.get(interval)

    if granularity is None:
        return None

    period_days = {
        "5d": 5,
        "1mo": 30,
        "3mo": 90,
        "6mo": 180,
        "1y": 365,
        "2y": 730
    }

    days = period_days.get(period)

    if days is None:
        return None

    try:
        symbol = COINBASE_ASSETS[asset]

        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)

        all_candles = []

        chunk_seconds = granularity * 290
        current_start = start_date

        while current_start < end_date:

            current_end = min(
                current_start + timedelta(
                    seconds=chunk_seconds
                ),
                end_date
            )

            url = (
                "https://api.exchange.coinbase.com"
                f"/products/{symbol}/candles"
            )

            params = {
                "start": current_start.isoformat(),
                "end": current_end.isoformat(),
                "granularity": granularity
            }

            response = requests.get(
                url,
                params=params,
                timeout=15,
                headers={
                    "Accept": "application/json"
                }
            )

            response.raise_for_status()

            candles = response.json()

            if isinstance(candles, list):
                all_candles.extend(candles)

            current_start = current_end

        if not all_candles:
            return None

        data = pd.DataFrame(
            all_candles,
            columns=[
                "Time",
                "Low",
                "High",
                "Open",
                "Close",
                "Volume"
            ]
        )

        data["Time"] = pd.to_datetime(
            data["Time"],
            unit="s",
            utc=True
        )

        data = data.set_index("Time")

        data = data.sort_index()

        data = data[~data.index.duplicated(keep="last")]

        data = data[
            ["Open", "High", "Low", "Close", "Volume"]
        ]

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
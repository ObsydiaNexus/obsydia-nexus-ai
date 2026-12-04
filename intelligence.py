import numpy as np
import pandas as pd


# ==========================================
# OBSYDIA NEXUS AI — INTELLIGENCE CORE
# ADVANCED MARKET ANALYSIS ENGINE
# ==========================================

VERSION = "2.0"


def analyze_intelligence(data):

    if data is None or not isinstance(data, pd.DataFrame):
        return None

    if data.empty or len(data) < 50:
        return None

    try:

        df = data.copy()

        # ----------------------------------
        # NORMALISATION DES DONNEES
        # ----------------------------------

        required = ["Close"]

        for column in required:
            if column not in df.columns:
                return None

        close = pd.to_numeric(
            df["Close"], errors="coerce"
        )

        close = close.replace(
            [np.inf, -np.inf], np.nan
        ).dropna()

        if len(close) < 50:
            return None

        price = float(close.iloc[-1])

        if price <= 0:
            return None

        # ----------------------------------
        # RENDEMENTS
        # ----------------------------------

        returns = close.pct_change().dropna()

        daily_change = float(
            returns.iloc[-1] * 100
        )

        volatility = float(
            returns.rolling(20).std().iloc[-1] * 100
        )

        annualized_volatility = float(
            volatility * np.sqrt(365)
        )

        # ----------------------------------
        # MOYENNES MOBILES
        # ----------------------------------

        ema20 = close.ewm(
            span=20, adjust=False
        ).mean()

        ema50 = close.ewm(
            span=50, adjust=False
        ).mean()

        ema200 = close.ewm(
            span=200, adjust=False
        ).mean()

        ma7 = close.rolling(7).mean()
        ma20 = close.rolling(20).mean()

        # ----------------------------------
        # RSI 14
        # ----------------------------------

        delta = close.diff()

        gains = delta.clip(lower=0)
        losses = -delta.clip(upper=0)

        avg_gain = gains.ewm(
            alpha=1 / 14,
            adjust=False,
            min_periods=14
        ).mean()

        avg_loss = losses.ewm(
            alpha=1 / 14,
            adjust=False,
            min_periods=14
        ).mean()

        rs = avg_gain / avg_loss.replace(0, np.nan)

        rsi_series = 100 - (100 / (1 + rs))

        rsi = float(rsi_series.iloc[-1])

        if not np.isfinite(rsi):
            rsi = 50.0

        # ----------------------------------
        # MACD
        # ----------------------------------

        ema12 = close.ewm(
            span=12, adjust=False
        ).mean()

        ema26 = close.ewm(
            span=26, adjust=False
        ).mean()

        macd = ema12 - ema26

        signal_line = macd.ewm(
            span=9, adjust=False
        ).mean()

        macd_value = float(macd.iloc[-1])

        macd_signal = float(
            signal_line.iloc[-1]
        )

        macd_histogram = float(
            macd.iloc[-1] - signal_line.iloc[-1]
        )

        # ----------------------------------
        # BOLLINGER BANDS
        # ----------------------------------

        bb_middle = close.rolling(20).mean()

        bb_std = close.rolling(20).std()

        bb_upper = bb_middle + (2 * bb_std)
        bb_lower = bb_middle - (2 * bb_std)

        upper = float(bb_upper.iloc[-1])
        lower = float(bb_lower.iloc[-1])

        middle = float(bb_middle.iloc[-1])

        if upper > lower:
            bb_position = (
                (price - lower) / (upper - lower)
            ) * 100
        else:
            bb_position = 50.0

        # ----------------------------------
        # ATR 14
        # ----------------------------------

        atr = None
        atr_percent = 0.0

        if all(
            column in df.columns
            for column in ["High", "Low"]
        ):

            high = pd.to_numeric(
                df["High"], errors="coerce"
            )

            low = pd.to_numeric(
                df["Low"], errors="coerce"
            )

            aligned = pd.concat(
                [high, low, close],
                axis=1
            ).dropna()

            if len(aligned) >= 14:

                h = aligned.iloc[:, 0]
                l = aligned.iloc[:, 1]
                c = aligned.iloc[:, 2]

                previous_close = c.shift(1)

                true_range = pd.concat(
                    [
                        h - l,
                        (h - previous_close).abs(),
                        (l - previous_close).abs()
                    ],
                    axis=1
                ).max(axis=1)

                atr_series = true_range.ewm(
                    alpha=1 / 14,
                    adjust=False
                ).mean()

                atr = float(atr_series.iloc[-1])

                atr_percent = (
                    atr / price
                ) * 100

        # ----------------------------------
        # ADX 14
        # ----------------------------------

        adx = None

        if all(
            column in df.columns
            for column in ["High", "Low"]
        ):

            high = pd.to_numeric(
                df["High"], errors="coerce"
            )

            low = pd.to_numeric(
                df["Low"], errors="coerce"
            )

            up_move = high.diff()
            down_move = -low.diff()

            plus_dm = up_move.where(
                (up_move > down_move) & (up_move > 0),
                0.0
            )

            minus_dm = down_move.where(
                (down_move > up_move) & (down_move > 0),
                0.0
            )

            tr = pd.concat(
                [
                    high - low,
                    (high - close.shift(1)).abs(),
                    (low - close.shift(1)).abs()
                ],
                axis=1
            ).max(axis=1)

            smooth_tr = tr.ewm(
                alpha=1 / 14,
                adjust=False
            ).mean()

            plus_di = (
                100 * plus_dm.ewm(
                    alpha=1 / 14,
                    adjust=False
                ).mean() / smooth_tr.replace(0, np.nan)
            )

            minus_di = (
                100 * minus_dm.ewm(
                    alpha=1 / 14,
                    adjust=False
                ).mean() / smooth_tr.replace(0, np.nan)
            )

            dx = (
                100 * (plus_di - minus_di).abs()
                / (plus_di + minus_di).replace(0, np.nan)
            )

            adx_series = dx.ewm(
                alpha=1 / 14,
                adjust=False
            ).mean()

            value = adx_series.iloc[-1]

            if pd.notna(value):
                adx = float(value)

        # ----------------------------------
        # VOLUME INTELLIGENCE
        # ----------------------------------

        volume_ratio = None

        if "Volume" in df.columns:

            volume = pd.to_numeric(
                df["Volume"], errors="coerce"
            )

            volume_average = volume.rolling(20).mean()

            if (
                pd.notna(volume.iloc[-1])
                and pd.notna(volume_average.iloc[-1])
                and volume_average.iloc[-1] > 0
            ):

                volume_ratio = float(
                    volume.iloc[-1]
                    / volume_average.iloc[-1]
                )

        # ----------------------------------
        # DRAWDOWN
        # ----------------------------------

        rolling_peak = close.rolling(
            90, min_periods=1
        ).max()

        drawdown = (
            (price / float(rolling_peak.iloc[-1])) - 1
        ) * 100

        # ----------------------------------
        # TREND INTELLIGENCE
        # ----------------------------------

        e20 = float(ema20.iloc[-1])
        e50 = float(ema50.iloc[-1])
        e200 = float(ema200.iloc[-1])

        if e20 > e50 > e200:
            trend = "Haussière forte"

        elif e20 > e50:
            trend = "Haussière"

        elif e20 < e50 < e200:
            trend = "Baissière forte"

        elif e20 < e50:
            trend = "Baissière"

        else:
            trend = "Neutre"

        # ----------------------------------
        # MARKET REGIME
        # ----------------------------------

        if volatility >= 5:
            regime = "Volatilité extrême"

        elif adx is not None and adx >= 25:
            regime = "Marché directionnel"

        elif volatility <= 1:
            regime = "Marché calme"

        else:
            regime = "Marché instable"

        # ----------------------------------
        # SCORE DE RISQUE
        # ----------------------------------

        risk = 0

        if volatility > 2:
            risk += min(volatility * 5, 25)

        if volatility > 4:
            risk += 15

        if drawdown < -10:
            risk += 15

        if daily_change < -3:
            risk += 15

        if rsi < 25:
            risk += 10

        if rsi > 80:
            risk += 10

        if trend == "Baissière forte":
            risk += 20

        risk_score = int(
            np.clip(risk, 0, 100)
        )

        # ----------------------------------
        # SCORE DE TENDANCE
        # ----------------------------------

        trend_score = 50

        if e20 > e50:
            trend_score += 15
        else:
            trend_score -= 15

        if e50 > e200:
            trend_score += 15
        else:
            trend_score -= 15

        if macd_histogram > 0:
            trend_score += 10
        else:
            trend_score -= 10

        if adx is not None and adx >= 25:
            trend_score += 10

        trend_score = int(
            np.clip(trend_score, 0, 100)
        )

        # ----------------------------------
        # ANOMALY DETECTION
        # ----------------------------------

        anomalies = []

        if abs(daily_change) >= 5:
            anomalies.append(
                "Variation quotidienne exceptionnelle"
            )

        if volatility >= 5:
            anomalies.append(
                "Volatilité anormalement élevée"
            )

        if volume_ratio is not None and volume_ratio >= 2.5:
            anomalies.append(
                "Volume inhabituellement élevé"
            )

        if price < lower:
            anomalies.append(
                "Prix sous la bande basse de Bollinger"
            )

        if price > upper:
            anomalies.append(
                "Prix au-dessus de la bande haute de Bollinger"
            )

        # ----------------------------------
        # SIGNAL INTELLIGENCE
        # ----------------------------------

        bullish_points = 0
        bearish_points = 0

        if e20 > e50:
            bullish_points += 2
        else:
            bearish_points += 2

        if e50 > e200:
            bullish_points += 2
        else:
            bearish_points += 2

        if macd_histogram > 0:
            bullish_points += 2
        else:
            bearish_points += 2

        if rsi >= 55:
            bullish_points += 1

        elif rsi <= 45:
            bearish_points += 1

        if price > middle:
            bullish_points += 1
        else:
            bearish_points += 1

        if volume_ratio is not None and volume_ratio >= 1.5:

            if daily_change > 0:
                bullish_points += 1

            elif daily_change < 0:
                bearish_points += 1

        if bullish_points >= bearish_points + 3:
            signal = "Biais haussier"

        elif bearish_points >= bullish_points + 3:
            signal = "Biais baissier"

        else:
            signal = "Neutre"

        # ----------------------------------
        # CONFIDENCE ENGINE
        # ----------------------------------

        total_points = (
            bullish_points + bearish_points
        )

        if total_points > 0:

            agreement = (
                max(bullish_points, bearish_points)
                / total_points
            )

        else:
            agreement = 0.5

        confidence = int(
            np.clip(agreement * 100, 0, 100)
        )

        if len(close) < 200:
            confidence = min(confidence, 65)

        if volatility >= 5:
            confidence = min(confidence, 60)

        if len(anomalies) >= 3:
            confidence = min(confidence, 55)

        # ----------------------------------
        # WARNING SYSTEM
        # ----------------------------------

        if risk_score >= 75:
            warning = "Risque critique"

        elif risk_score >= 50:
            warning = "Risque élevé"

        elif volatility >= 4:
            warning = "Volatilité élevée"

        elif daily_change <= -3:
            warning = "Alerte de baisse"

        else:
            warning = "Situation stable"

        # ----------------------------------
        # FINAL INTELLIGENCE
        # ----------------------------------

        return {

            "version": VERSION,

            # Compatibilité ancienne version

            "price": round(price, 4),
            "trend": trend,
            "daily_change": round(daily_change, 2),
            "volatility": round(volatility, 2),
            "warning": warning,
            "signal": signal,

            # Intelligence avancée

            "rsi": round(rsi, 2),

            "macd": round(macd_value, 6),
            "macd_signal": round(macd_signal, 6),
            "macd_histogram": round(
                macd_histogram, 6
            ),

            "ema20": round(e20, 4),
            "ema50": round(e50, 4),
            "ema200": round(e200, 4),

            "bollinger_upper": round(upper, 4),
            "bollinger_middle": round(middle, 4),
            "bollinger_lower": round(lower, 4),
            "bollinger_position": round(
                bb_position, 2
            ),

            "atr": (
                round(atr, 6)
                if atr is not None else None
            ),

            "atr_percent": round(
                atr_percent, 2
            ),

            "adx": (
                round(adx, 2)
                if adx is not None else None
            ),

            "volume_ratio": (
                round(volume_ratio, 2)
                if volume_ratio is not None else None
            ),

            "drawdown": round(drawdown, 2),

            "annualized_volatility": round(
                annualized_volatility, 2
            ),

            "market_regime": regime,

            "risk_score": risk_score,

            "trend_score": trend_score,

            "confidence": confidence,

            "bullish_points": bullish_points,

            "bearish_points": bearish_points,

            "anomalies": anomalies,

            "anomaly_count": len(anomalies),

            "recommendation": (
                "Surveillance renforcée"
                if risk_score >= 75
                else "Analyse complémentaire nécessaire"
                if risk_score >= 50
                else "Conditions relativement stables"
            )
        }

    except Exception as error:

        print(
            "OBSYDIA INTELLIGENCE ERROR:",
            str(error)
        )

        return None
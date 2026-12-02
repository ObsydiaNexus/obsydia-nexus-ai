import pandas as pd
import numpy as np
from datetime import datetime


# ==========================================
# OBSYDIA NEXUS AI — MOTEUR CENTRAL
# ==========================================

VERSION = "1.0"


MODULES = {
    "01": "Capital Guardian",
    "02": "Risk Guardian",
    "03": "Crash Predictor",
    "04": "Market Scanner",
    "05": "AI Decision Engine",
    "06": "Smart Recovery",
    "07": "Portfolio Manager",
    "08": "Volatility Monitor",
    "09": "Trend Detector",
    "10": "Liquidity Watch",
    "11": "Loss Controller",
    "12": "Profit Protector",
    "13": "Entry Analyzer",
    "14": "Exit Analyzer",
    "15": "Strategy Simulator",
    "16": "Nexus Intelligence"
}


# ==========================================
# GESTION DU CAPITAL
# ==========================================

def capital_distribution(capital, reserve_rate=0.56):

    capital = max(0, float(capital))

    reserve_rate = min(
        max(float(reserve_rate), 0),
        1
    )

    reserve = capital * reserve_rate
    available = capital - reserve

    return {
        "capital": round(capital, 2),
        "reserve": round(reserve, 2),
        "available": round(available, 2),
        "reserve_rate": reserve_rate
    }


# ==========================================
# GESTION DU RISQUE
# ==========================================

def risk_analysis(volatility, drawdown, liquidity):

    volatility = min(max(float(volatility), 0), 100)
    drawdown = min(max(float(drawdown), 0), 100)
    liquidity = min(max(float(liquidity), 0), 100)

    risk_score = (
        volatility * 0.40
        + drawdown * 0.40
        + (100 - liquidity) * 0.20
    )

    if risk_score >= 75:
        level = "CRITIQUE"
        action = "PROTECTION MAXIMALE"

    elif risk_score >= 55:
        level = "ÉLEVÉ"
        action = "RÉDUIRE L'EXPOSITION"

    elif risk_score >= 30:
        level = "MODÉRÉ"
        action = "SURVEILLANCE"

    else:
        level = "FAIBLE"
        action = "RISQUE LIMITÉ"

    return {
        "score": round(risk_score, 2),
        "level": level,
        "action": action
    }


# ==========================================
# ANALYSE DU MARCHÉ
# ==========================================

def market_analysis(prices):

    if prices is None or len(prices) < 20:
        return {
            "trend": "DONNÉES INSUFFISANTES",
            "change": 0,
            "volatility": 0
        }

    prices = pd.Series(prices).dropna()

    if len(prices) < 20:
        return {
            "trend": "DONNÉES INSUFFISANTES",
            "change": 0,
            "volatility": 0
        }

    change = (
        (prices.iloc[-1] / prices.iloc[0]) - 1
    ) * 100

    volatility = prices.pct_change().std() * 100

    if change > 2:
        trend = "HAUSSIER"

    elif change < -2:
        trend = "BAISSIER"

    else:
        trend = "LATÉRAL"

    return {
        "trend": trend,
        "change": round(float(change), 2),
        "volatility": round(float(volatility), 2)
    }


# ==========================================
# DÉTECTION DES ALERTES
# ==========================================

def crash_analysis(volatility, drawdown, market_change):

    score = (
        float(volatility) * 0.35
        + float(drawdown) * 0.45
        + max(0, -float(market_change)) * 0.20
    )

    score = min(max(score, 0), 100)

    if score >= 70:
        alert = "ALERTE ROUGE"

    elif score >= 45:
        alert = "ALERTE ORANGE"

    elif score >= 25:
        alert = "VIGILANCE"

    else:
        alert = "STABLE"

    return {
        "score": round(score, 2),
        "alert": alert,
        "prediction_type": "INDICATEUR DE RISQUE, PAS UNE PRÉDICTION CERTAINE"
    }


# ==========================================
# MOTEUR DE DÉCISION
# ==========================================

def decision_engine(risk, trend):

    if risk["level"] == "CRITIQUE":
        return "PROTÉGER LE CAPITAL"

    if risk["level"] == "ÉLEVÉ":
        return "LIMITER LES POSITIONS"

    if trend == "HAUSSIER":
        return "SURVEILLER LES OPPORTUNITÉS"

    if trend == "BAISSIER":
        return "ATTENDRE ET ANALYSER"

    return "NEUTRE : AUCUNE ACTION"


# ==========================================
# SIMULATION DE RÉCUPÉRATION
# ==========================================

def recovery_simulation(capital, loss_percent):

    capital = max(0, float(capital))
    loss_percent = min(max(float(loss_percent), 0), 99.99)

    remaining = capital * (1 - loss_percent / 100)

    if remaining <= 0:
        recovery_needed = None
    else:
        recovery_needed = (
            (capital / remaining) - 1
        ) * 100

    return {
        "initial_capital": round(capital, 2),
        "remaining_capital": round(remaining, 2),
        "recovery_needed_percent": (
            round(recovery_needed, 2)
            if recovery_needed is not None
            else None
        )
    }


# ==========================================
# HISTORIQUE
# ==========================================

def create_history_entry(action, details):

    return {
        "date": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "action": str(action),
        "details": str(details)
    }


# ==========================================
# INFORMATIONS DU SYSTÈME
# ==========================================

def system_status():

    return {
        "name": "OBSYDIA NEXUS AI",
        "version": VERSION,
        "modules": len(MODULES),
        "mode": "SIMULATION",
        "real_trading": False,
        "market_data": "NON CONNECTÉES"
    }
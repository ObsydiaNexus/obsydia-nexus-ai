import streamlit as st
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from engine import (
    MODULES,
    capital_distribution,
    risk_analysis,
    market_analysis,
    crash_analysis,
    decision_engine,
    recovery_simulation,
    system_status
)

st.set_page_config(
    page_title="OBSYDIA NEXUS AI",
    page_icon="🌑",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #080b14;
    color: #e8eaf6;
}
[data-testid="stSidebar"] {
    background: #111827;
}
h1, h2, h3 {
    color: #c5a3ff;
}
</style>
""", unsafe_allow_html=True)

st.title("🌑 OBSYDIA NEXUS AI")
st.caption("INTELLIGENCE • PROTECTION • STRATÉGIE")

# MENU
menu = [
    "Dashboard",
    "Capital Guardian",
    "Risk Guardian",
    "Crash Predictor",
    "Market Scanner",
    "AI Decision Engine",
    "Smart Recovery",
    "Portfolio Manager",
    "Volatility Monitor",
    "Trend Detector",
    "Liquidity Watch",
    "Loss Controller",
    "Profit Protector",
    "Entry Analyzer",
    "Exit Analyzer",
    "Strategy Simulator",
    "Nexus Intelligence",
    "Historique"
]

page = st.sidebar.selectbox("NAVIGATION", menu)

st.sidebar.markdown("---")
st.sidebar.subheader("Configuration du capital")

capital = st.sidebar.number_input(
    "Capital disponible (€)",
    min_value=0.0,
    value=0.0,
    step=10.0
)

reserve_rate = st.sidebar.slider(
    "Réserve de protection (%)",
    0, 100, 56
)

distribution = capital_distribution(
    capital,
    reserve_rate / 100
)

st.sidebar.metric("Capital total", f"{capital:.2f} €")
st.sidebar.metric("Réserve", f"{distribution['reserve']:.2f} €")
st.sidebar.metric("Capital mobilisable", f"{distribution['available']:.2f} €")

# DONNÉES DE SIMULATION
if "history" not in st.session_state:
    st.session_state.history = []

st.sidebar.markdown("---")
st.sidebar.caption("MODE SIMULATION — AUCUN ORDRE RÉEL")

# DASHBOARD
if page == "Dashboard":

    st.header("Tableau de bord central")

    a, b, c = st.columns(3)

    a.metric("Capital", f"{capital:.2f} €")
    b.metric("Réserve protégée", f"{distribution['reserve']:.2f} €")
    c.metric("Capital mobilisable", f"{distribution['available']:.2f} €")

    st.markdown("---")

    st.subheader("Architecture OBSYDIA")

    st.write(f"Modules intégrés : {len(MODULES)}")

    for number, name in MODULES.items():
        st.write(f"🟢 {number} — {name}")

    st.info("Les analyses nécessitent des données de marché réelles ou des données de simulation.")

# CAPITAL GUARDIAN
elif page == "Capital Guardian":

    st.header("Capital Guardian")

    st.metric("Capital total", f"{capital:.2f} €")
    st.metric("Réserve", f"{distribution['reserve']:.2f} €")
    st.metric("Capital mobilisable", f"{distribution['available']:.2f} €")

    st.progress(reserve_rate / 100)

    st.warning("La réserve est une règle de répartition comptable, pas une garantie contre les pertes.")

# RISK GUARDIAN
elif page == "Risk Guardian":

    st.header("Risk Guardian")

    volatility = st.slider("Volatilité simulée", 0, 100, 20)
    drawdown = st.slider("Baisse maximale simulée", 0, 100, 10)
    liquidity = st.slider("Liquidité simulée", 0, 100, 80)

    result = risk_analysis(volatility, drawdown, liquidity)

    st.metric("Score de risque", result["score"])
    st.subheader(result["level"])
    st.warning(result["action"])

# CRASH PREDICTOR
elif page == "Crash Predictor":

    st.header("Crash Predictor")

    volatility = st.slider("Volatilité", 0, 100, 30)
    drawdown = st.slider("Baisse du marché", 0, 100, 20)
    market_change = st.slider("Variation du marché (%)", -50, 50, 0)

    result = crash_analysis(
        volatility,
        drawdown,
        market_change
    )

    st.metric("Indicateur de risque", result["score"])
    st.subheader(result["alert"])
    st.warning(result["prediction_type"])

# MARKET SCANNER
elif page == "Market Scanner":

    st.header("Market Scanner")

    asset = st.selectbox(
        "Actif à analyser",
        ["Bitcoin", "Ethereum", "Solana", "BNB", "XRP"]
    )

    st.info(f"Actif sélectionné : {asset}")
    st.warning("Connexion aux données de marché non activée.")

# AI DECISION ENGINE
elif page == "AI Decision Engine":

    st.header("AI Decision Engine")

    risk = st.selectbox(
        "Niveau de risque",
        ["FAIBLE", "MODÉRÉ", "ÉLEVÉ", "CRITIQUE"]
    )

    trend = st.selectbox(
        "Tendance simulée",
        ["HAUSSIER", "BAISSIER", "LATÉRAL"]
    )

    risk_data = {"level": risk}

    decision = decision_engine(risk_data, trend)

    st.subheader("Décision du moteur")
    st.info(decision)

    st.caption("Moteur de règles simulé, pas une intelligence artificielle prédictive.")

# SMART RECOVERY
elif page == "Smart Recovery":

    st.header("Smart Recovery")

    loss = st.slider("Perte simulée (%)", 0, 95, 20)

    result = recovery_simulation(capital, loss)

    st.metric(
        "Capital restant",
        f"{result['remaining_capital']:.2f} €"
    )

    if result["recovery_needed_percent"] is not None:
        st.metric(
            "Hausse nécessaire pour revenir au capital initial",
            f"{result['recovery_needed_percent']:.2f} %"
        )

# PORTFOLIO MANAGER
elif page == "Portfolio Manager":

    st.header("Portfolio Manager")

    st.write("Répartition théorique du capital")

    st.metric("Réserve", f"{distribution['reserve']:.2f} €")
    st.metric("Disponible", f"{distribution['available']:.2f} €")

    st.warning("Aucun portefeuille réel n'est connecté.")

# VOLATILITY MONITOR
elif page == "Volatility Monitor":

    st.header("Volatility Monitor")

    value = st.slider("Volatilité simulée", 0, 100, 25)

    st.metric("Volatilité", f"{value}%")

    if value >= 70:
        st.error("Volatilité critique")
    elif value >= 40:
        st.warning("Volatilité élevée")
    else:
        st.success("Volatilité modérée")

# TREND DETECTOR
elif page == "Trend Detector":

    st.header("Trend Detector")

    trend = st.selectbox(
        "Tendance simulée",
        ["HAUSSIÈRE", "BAISSIÈRE", "LATÉRALE"]
    )

    st.subheader(trend)

# LIQUIDITY WATCH
elif page == "Liquidity Watch":

    st.header("Liquidity Watch")

    liquidity = st.slider("Liquidité simulée", 0, 100, 75)

    st.metric("Indice de liquidité", liquidity)

# LOSS CONTROLLER
elif page == "Loss Controller":

    st.header("Loss Controller")

    loss_limit = st.slider("Limite de perte (%)", 1, 50, 10)

    st.metric("Limite configurée", f"{loss_limit}%")

# PROFIT PROTECTOR
elif page == "Profit Protector":

    st.header("Profit Protector")

    profit = st.number_input("Gain simulé (€)", min_value=0.0)

    protection = profit * 0.50

    st.metric("Gain simulé", f"{profit:.2f} €")
    st.metric("Part mise en réserve", f"{protection:.2f} €")

# ENTRY ANALYZER
elif page == "Entry Analyzer":

    st.header("Entry Analyzer")

    st.info("Analyse d'entrée en attente de données de marché.")

# EXIT ANALYZER
elif page == "Exit Analyzer":

    st.header("Exit Analyzer")

    st.info("Analyse de sortie en attente de données de marché.")

# STRATEGY SIMULATOR
elif page == "Strategy Simulator":

    st.header("Strategy Simulator")

    initial = st.number_input(
        "Capital initial (€)",
        min_value=0.0,
        value=100.0
    )

    variation = st.slider("Variation simulée (%)", -90, 100, 5)

    final = initial * (1 + variation / 100)

    st.metric("Capital final simulé", f"{final:.2f} €")

# NEXUS INTELLIGENCE
elif page == "Nexus Intelligence":

    st.header("Nexus Intelligence")

    status = system_status()

    for key, value in status.items():
        st.write(f"**{key} :** {value}")

# HISTORIQUE
elif page == "Historique":

    st.header("Historique")

    if st.session_state.history:
        st.dataframe(
            pd.DataFrame(st.session_state.history),
            use_container_width=True
        )
    else:
        st.info("Aucune opération enregistrée.")

st.markdown("---")
st.caption("OBSYDIA NEXUS AI • VERSION 1.0 • SIMULATION")
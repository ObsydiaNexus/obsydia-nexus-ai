import streamlit as st
import pandas as pd

from engine import (
    MODULES,
    capital_distribution,
    risk_analysis,
    crash_analysis,
    decision_engine,
    recovery_simulation,
    system_status
)

from market_data import (
    ASSETS,
    get_market_data,
    get_live_market_data,
    analyze_market
)

from storage import (
    load_history,
    add_history,
    load_settings,
    save_settings
)

from intelligence import analyze_intelligence


# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="OBSYDIA NEXUS AI",
    page_icon="🌑",
    layout="wide"
)


# ==========================================
# DESIGN
# ==========================================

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

.stMetric {
    background: #111827;
    padding: 15px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# IDENTITÉ
# ==========================================

st.title("🌑 OBSYDIA NEXUS AI")

st.caption(
    "INTELLIGENCE • PROTECTION • STRATÉGIE"
)


# ==========================================
# MÉMOIRE
# ==========================================

settings = load_settings() or {}
history = load_history() or []


# ==========================================
# NAVIGATION
# ==========================================

extra_pages = [
    "AI Market Intelligence",
    "Live Market Data",
    "Historique"
]

menu = list(dict.fromkeys(
    ["Dashboard"]
    + list(MODULES.values())
    + extra_pages
    + ["NEXUS GLOBAL INTELLIGENCE"]
))

page = st.sidebar.selectbox(
    "NAVIGATION",
    menu
)


# ==========================================
# CAPITAL GUARDIAN
# ==========================================

st.sidebar.markdown("---")

st.sidebar.subheader(
    "Configuration du capital"
)

capital = st.sidebar.number_input(
    "Capital total (€)",
    min_value=0.0,
    value=0.0,
    step=10.0,
    key="global_capital"
)

reserve_rate = st.sidebar.slider(
    "Réserve de protection (%)",
    0,
    100,
    int(settings.get("reserve_rate", 56)),
    key="global_reserve_rate"
)

if reserve_rate != settings.get("reserve_rate", 56):

    settings["reserve_rate"] = reserve_rate

    save_settings(settings)


distribution = capital_distribution(
    capital,
    reserve_rate / 100
)

reserve_amount = distribution["reserve"]
available_amount = distribution["available"]

st.sidebar.metric(
    "Capital total",
    f"{capital:.2f} €"
)

st.sidebar.metric(
    "Réserve",
    f"{reserve_amount:.2f} €"
)

st.sidebar.metric(
    "Disponible",
    f"{available_amount:.2f} €"
)

st.sidebar.caption(
    "MODE SIMULATION"
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.header("Tableau de bord central")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Capital",
        f"{capital:.2f} €"
    )

    col2.metric(
        "Réserve",
        f"{reserve_amount:.2f} €"
    )

    col3.metric(
        "Disponible",
        f"{available_amount:.2f} €"
    )

    st.progress(reserve_rate / 100)

    st.subheader("Architecture OBSYDIA")

    for number, name in MODULES.items():

        st.write(
            f"🟢 {number} — {name}"
        )

    st.info(
        "OBSYDIA NEXUS AI opérationnel en mode simulation."
    )


# ==========================================
# CAPITAL GUARDIAN
# ==========================================

elif page == "Capital Guardian":

    st.header("🛡️ CAPITAL GUARDIAN")

    col1, col2 = st.columns(2)

    col1.metric(
        "Capital protégé",
        f"{reserve_amount:.2f} €"
    )

    col2.metric(
        "Capital disponible",
        f"{available_amount:.2f} €"
    )

    st.progress(reserve_rate / 100)

    st.warning(
        "La réserve est une règle de répartition "
        "et ne garantit pas l'absence de pertes."
    )


# ==========================================
# RISK GUARDIAN
# ==========================================

elif page == "Risk Guardian":

    st.header("🔐 RISK GUARDIAN")

    volatility = st.slider(
        "Volatilité",
        0,
        100,
        20
    )

    drawdown = st.slider(
        "Baisse maximale",
        0,
        100,
        10
    )

    liquidity = st.slider(
        "Liquidité",
        0,
        100,
        80
    )

    result = risk_analysis(
        volatility,
        drawdown,
        liquidity
    )

    st.metric(
        "Score de risque",
        result["score"]
    )

    st.subheader(
        result["level"]
    )

    st.warning(
        result["action"]
    )


# ==========================================
# CRASH PREDICTOR
# ==========================================

elif page == "Crash Predictor":

    st.header("🚨 CRASH PREDICTOR")

    st.caption(
        "Surveillance des risques de baisse des marchés crypto."
    )

    if st.button(
        "LANCER LA DÉTECTION DES RISQUES",
        key="crash_scan"
    ):

        crash_results = []

        progress = st.progress(0)
        status = st.empty()

        assets_list = list(ASSETS.keys())

        total = len(assets_list)

        for index, asset in enumerate(assets_list):

            status.write(
                f"Analyse de {asset} "
                f"({index + 1}/{total})..."
            )

            try:

                data = get_market_data(
                    asset,
                    period="3mo",
                    interval="1d"
                )

                analysis = analyze_market(data)

                if analysis is not None:

                    volatility = analysis["volatility"]

                    daily_change = analysis["daily_change"]

                    weekly_change = analysis["weekly_change"]

                    recent_data = data["Close"].dropna()

                    if len(recent_data) >= 20:

                        highest = recent_data.tail(20).max()

                        current = recent_data.iloc[-1]

                        drawdown = (
                            current / highest - 1
                        ) * 100

                    else:

                        drawdown = 0

                    score = 0

                    if volatility >= 5:
                        score += 30

                    elif volatility >= 3:
                        score += 15

                    if daily_change <= -5:
                        score += 30

                    elif daily_change <= -3:
                        score += 20

                    elif daily_change < 0:
                        score += 10

                    if weekly_change <= -10:
                        score += 25

                    elif weekly_change <= -5:
                        score += 15

                    if drawdown <= -15:
                        score += 15

                    elif drawdown <= -10:
                        score += 10

                    score = min(score, 100)

                    if score >= 70:

                        level = "CRITIQUE"
                        alert = "ALERTE CRITIQUE"

                    elif score >= 45:

                        level = "ÉLEVÉ"
                        alert = "RISQUE ÉLEVÉ"

                    elif score >= 20:

                        level = "MODÉRÉ"
                        alert = "VIGILANCE"

                    else:

                        level = "FAIBLE"
                        alert = "RISQUE FAIBLE"

                    crash_results.append({

                        "Cryptomonnaie": asset,

                        "Risque": score,

                        "Niveau": level,

                        "Variation 24h (%)": daily_change,

                        "Variation 7j (%)": weekly_change,

                        "Volatilité (%)": volatility,

                        "Baisse 20j (%)": round(
                            drawdown,
                            2
                        ),

                        "Alerte": alert

                    })

            except Exception:
                pass

            progress.progress(
                (index + 1) / total
            )

        progress.empty()
        status.empty()

        if crash_results:

            crash_df = pd.DataFrame(
                crash_results
            )

            crash_df = crash_df.sort_values(
                by="Risque",
                ascending=False
            )

            st.success(
                f"{len(crash_results)} actifs analysés."
            )

            st.subheader(
                "🚨 Tableau des risques"
            )

            st.dataframe(
                crash_df,
                use_container_width=True,
                hide_index=True
            )

            average_risk = crash_df["Risque"].mean()

            st.subheader(
                "🌐 Risque global du marché"
            )

            st.metric(
                "Indice moyen de risque",
                f"{average_risk:.1f}/100"
            )

            st.progress(
                min(int(average_risk), 100)
            )

            if average_risk >= 70:

                st.error(
                    "🔴 MARCHÉ SOUS TENSION"
                )

            elif average_risk >= 45:

                st.warning(
                    "🟠 VIGILANCE RENFORCÉE"
                )

            elif average_risk >= 20:

                st.info(
                    "🟡 SURVEILLANCE ACTIVE"
                )

            else:

                st.success(
                    "🟢 MARCHÉ STABLE"
                )

            critical = crash_df[
                crash_df["Niveau"].isin([
                    "CRITIQUE",
                    "ÉLEVÉ"
                ])
            ]

            st.subheader(
                "⚠️ Cryptomonnaies sous surveillance"
            )

            if not critical.empty:

                st.dataframe(
                    critical,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.success(
                    "Aucun actif classé en risque élevé."
                )

            st.caption(
                "Indice expérimental basé sur les variations, "
                "la volatilité et les baisses historiques. "
                "Il ne prédit pas les krachs."
            )

        else:

            st.error(
                "Données insuffisantes pour analyser le marché."
            )


# ==========================================
# AI DECISION ENGINE
# ==========================================

elif page == "AI Decision Engine":

    st.header("🧠 AI DECISION ENGINE")

    st.caption(
        "Analyse décisionnelle multi-cryptomonnaies."
    )

    if st.button(
        "LANCER L'ANALYSE DÉCISIONNELLE",
        key="decision_scan"
    ):

        decisions = []

        progress = st.progress(0)
        status = st.empty()

        assets_list = list(ASSETS.keys())

        total = len(assets_list)

        for index, asset in enumerate(assets_list):

            status.write(
                f"Évaluation de {asset}..."
            )

            try:

                data = get_market_data(
                    asset,
                    period="3mo",
                    interval="1d"
                )

                analysis = analyze_market(data)

                if analysis is not None:

                    trend = analysis["trend"]

                    volatility = analysis["volatility"]

                    weekly_change = analysis["weekly_change"]

                    daily_change = analysis["daily_change"]

                    score = 50

                    if trend == "HAUSSIÈRE":
                        score += 20

                    else:
                        score -= 20

                    if weekly_change > 0:
                        score += 15

                    else:
                        score -= 15

                    if daily_change > 0:
                        score += 10

                    else:
                        score -= 10

                    if volatility < 3:
                        score += 10

                    elif volatility >= 5:
                        score -= 15

                    score = max(
                        0,
                        min(100, score)
                    )

                    if score >= 75:

                        decision = "CONFIGURATION FAVORABLE"
                        risk = "MODÉRÉ"

                    elif score >= 55:

                        decision = "À SURVEILLER"
                        risk = "MODÉRÉ"

                    elif score >= 35:

                        decision = "PRUDENCE"
                        risk = "ÉLEVÉ"

                    else:

                        decision = "RISQUE IMPORTANT"
                        risk = "ÉLEVÉ"

                    decisions.append({

                        "Cryptomonnaie": asset,

                        "Score": score,

                        "Tendance": trend,

                        "Variation 24h (%)": daily_change,

                        "Variation 7j (%)": weekly_change,

                        "Volatilité (%)": volatility,

                        "Risque": risk,

                        "Décision": decision

                    })

            except Exception:
                pass

            progress.progress(
                (index + 1) / total
            )

        progress.empty()
        status.empty()

        if decisions:

            df = pd.DataFrame(decisions)

            df = df.sort_values(
                by="Score",
                ascending=False
            )

            st.success(
                f"{len(decisions)} actifs évalués."
            )

            st.subheader(
                "🏆 Classement décisionnel"
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            best = df.iloc[0]

            st.subheader(
                "⭐ Meilleure configuration détectée"
            )

            st.metric(
                best["Cryptomonnaie"],
                f"{best['Score']}/100"
            )

            st.info(
                best["Décision"]
            )

            risky = df[
                df["Risque"] == "ÉLEVÉ"
            ]

            st.subheader(
                "🛡️ Gestion des risques"
            )

            if not risky.empty:

                st.dataframe(
                    risky,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.success(
                    "Aucun actif classé en risque élevé."
                )

        else:

            st.error(
                "Impossible d'obtenir les données nécessaires."
            )


# ==========================================
# SMART RECOVERY
# ==========================================

elif page == "Smart Recovery":

    st.header("⚡ SMART RECOVERY")

    loss = st.slider(
        "Perte simulée (%)",
        0,
        95,
        20
    )

    result = recovery_simulation(
        capital,
        loss
    )

    st.metric(
        "Capital restant",
        f"{result['remaining_capital']:.2f} €"
    )

    if result["recovery_needed_percent"] is not None:

        st.metric(
            "Hausse nécessaire pour récupérer",
            f"{result['recovery_needed_percent']:.2f} %"
        )

    st.caption(
        "SMART RECOVERY • Simulation uniquement."
    )


# ==========================================
# MARKET SCANNER
# ==========================================

elif page == "Market Scanner":

    st.header("📡 MARKET SCANNER")

    st.caption(
        "Analyse automatique des cryptomonnaies."
    )

    if st.button(
        "LANCER LE SCAN COMPLET",
        key="market_scan"
    ):

        results = []

        progress = st.progress(0)

        status = st.empty()

        assets_list = list(ASSETS.keys())

        total = len(assets_list)

        for index, asset in enumerate(assets_list):

            status.write(
                f"Analyse de {asset}..."
            )

            try:

                data = get_market_data(
                    asset,
                    period="3mo",
                    interval="1d"
                )

                analysis = analyze_market(data)

                if analysis is not None:

                    live = get_live_market_data(asset)

                    price = (
                        live["price"]
                        if live is not None
                        else analysis["price"]
                    )

                    change = (
                        live["daily_change"]
                        if live is not None
                        and live.get("daily_change") is not None
                        else analysis["daily_change"]
                    )

                    volatility = analysis["volatility"]

                    trend = analysis["trend"]

                    if trend == "HAUSSIÈRE" and volatility < 5:

                        signal = "POSITIF"

                    elif trend == "BAISSIÈRE" and volatility >= 5:

                        signal = "RISQUE ÉLEVÉ"

                    elif trend == "BAISSIÈRE":

                        signal = "NÉGATIF"

                    else:

                        signal = "NEUTRE"

                    results.append({

                        "Cryptomonnaie": asset,

                        "Prix USD": round(price, 4),

                        "Variation 24h (%)": round(change, 2),

                        "Variation 7j (%)": analysis["weekly_change"],

                        "Volatilité (%)": volatility,

                        "Tendance": trend,

                        "Signal": signal

                    })

            except Exception:
                pass

            progress.progress(
                (index + 1) / total
            )

        progress.empty()
        status.empty()

        if results:

            df = pd.DataFrame(results)

            df = df.sort_values(
                by="Variation 7j (%)",
                ascending=False
            )

            st.success(
                f"{len(results)} actifs analysés."
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            best = df.iloc[0]

            st.subheader(
                "📈 Meilleure performance sur 7 jours"
            )

            st.metric(
                best["Cryptomonnaie"],
                f"{best['Variation 7j (%)']:.2f}%"
            )

            risky = df[
                df["Signal"] == "RISQUE ÉLEVÉ"
            ]

            st.subheader(
                "⚠️ Actifs à risque élevé"
            )

            if not risky.empty:

                st.dataframe(
                    risky,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "Aucun actif classé en risque élevé."
                )

        else:

            st.error(
                "Aucune donnée exploitable."
            )


# ==========================================
# PORTFOLIO MANAGER
# ==========================================

elif page == "Portfolio Manager":

    st.header("💼 PORTFOLIO MANAGER")

    st.metric(
        "Réserve",
        f"{reserve_amount:.2f} €"
    )

    st.metric(
        "Disponible",
        f"{available_amount:.2f} €"
    )

    st.info(
        "Aucun portefeuille réel connecté."
    )


# ==========================================
# VOLATILITY MONITOR
# ==========================================

elif page == "Volatility Monitor":

    st.header("📊 VOLATILITY MONITOR")

    value = st.slider(
        "Volatilité simulée",
        0,
        100,
        25
    )

    st.metric(
        "Volatilité",
        f"{value}%"
    )

    if value >= 70:

        st.error("Volatilité critique")

    elif value >= 40:

        st.warning("Volatilité élevée")

    else:

        st.success("Volatilité modérée")


# ==========================================
# TREND DETECTOR
# ==========================================

elif page == "Trend Detector":

    st.header("📈 TREND DETECTOR")

    trend = st.selectbox(
        "Tendance simulée",
        [
            "HAUSSIÈRE",
            "BAISSIÈRE",
            "LATÉRALE"
        ]
    )

    st.info(trend)


# ==========================================
# LIQUIDITY WATCH
# ==========================================

elif page == "Liquidity Watch":

    st.header("💧 LIQUIDITY WATCH")

    liquidity = st.slider(
        "Liquidité",
        0,
        100,
        75
    )

    st.metric(
        "Indice de liquidité",
        liquidity
    )


# ==========================================
# LOSS CONTROLLER
# ==========================================

elif page == "Loss Controller":

    st.header("🛑 LOSS CONTROLLER")

    limit = st.slider(
        "Limite de perte (%)",
        1,
        50,
        10
    )

    st.metric(
        "Limite configurée",
        f"{limit}%"
    )


# ==========================================
# PROFIT PROTECTOR
# ==========================================

elif page == "Profit Protector":

    st.header("💰 PROFIT PROTECTOR")

    profit = st.number_input(
        "Gain simulé (€)",
        min_value=0.0
    )

    protection = profit * 0.50

    st.metric(
        "Gain simulé",
        f"{profit:.2f} €"
    )

    st.metric(
        "Part mise en réserve",
        f"{protection:.2f} €"
    )


# ==========================================
# ENTRY ANALYZER
# ==========================================

elif page == "Entry Analyzer":

    st.header("🎯 ENTRY ANALYZER")

    st.info(
        "En attente de données de marché."
    )


# ==========================================
# EXIT ANALYZER
# ==========================================

elif page == "Exit Analyzer":

    st.header("🚪 EXIT ANALYZER")

    st.info(
        "En attente de données de marché."
    )


# ==========================================
# STRATEGY SIMULATOR
# ==========================================

elif page == "Strategy Simulator":

    st.header("♟️ STRATEGY SIMULATOR")

    initial = st.number_input(
        "Capital initial (€)",
        min_value=0.0,
        value=100.0
    )

    variation = st.slider(
        "Variation simulée (%)",
        -90,
        100,
        5
    )

    final = initial * (
        1 + variation / 100
    )

    st.metric(
        "Capital final simulé",
        f"{final:.2f} €"
    )


# ==========================================
# NEXUS INTELLIGENCE
# ==========================================

elif page == "Nexus Intelligence":

    st.header("🧠 NEXUS INTELLIGENCE")

    status_data = system_status()

    for key, value in status_data.items():

        st.write(
            f"**{key} :** {value}"
        )


# ==========================================
# AI MARKET INTELLIGENCE
# ==========================================

elif page == "AI Market Intelligence":

    st.header("🌐 AI MARKET INTELLIGENCE")
    st.caption("OBSYDIA NEXUS AI — Intelligence Core 2.0")

    market_assets = [
        asset for asset in [
            "Bitcoin",
            "Ethereum",
            "Solana",
            "XRP"
        ]
        if asset in ASSETS
    ]

    if market_assets:

        asset = st.selectbox(
            "Cryptomonnaie à analyser",
            market_assets,
            key="ai_market_asset"
        )

        if st.button(
            "LANCER L'ANALYSE INTELLIGENTE",
            key="ai_market_run"
        ):

            with st.spinner("NEXUS AI analyse le marché..."):

                live = get_live_market_data(asset)

                data = get_market_data(
                    asset,
                    period="1y",
                    interval="1d"
                )

                analysis = analyze_intelligence(data)

            if live is not None:

                st.subheader("📡 Données en direct")

                if isinstance(live, dict) and live.get("price") is not None:

                    st.metric(
                        "Prix actuel",
                        f"{float(live['price']):,.4f} USD"
                    )

                else:
                    st.warning("Prix en direct indisponible.")

            if analysis is not None:

                st.success("Analyse NEXUS AI terminée.")

                st.subheader("🧠 Intelligence centrale")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Signal",
                    analysis["signal"]
                )

                col2.metric(
                    "Tendance",
                    analysis["trend"]
                )

                col3.metric(
                    "Confiance",
                    f"{analysis['confidence']}/100"
                )

                st.subheader("📊 Indicateurs techniques")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "RSI",
                    analysis["rsi"]
                )

                col2.metric(
                    "MACD",
                    analysis["macd"]
                )

                col3.metric(
                    "ADX",
                    analysis["adx"]
                    if analysis["adx"] is not None
                    else "N/A"
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "EMA 20",
                    analysis["ema20"]
                )

                col2.metric(
                    "EMA 50",
                    analysis["ema50"]
                )

                col3.metric(
                    "EMA 200",
                    analysis["ema200"]
                )

                st.subheader("🛡️ Protection du capital")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Risque",
                    f"{analysis['risk_score']}/100"
                )

                col2.metric(
                    "Score tendance",
                    f"{analysis['trend_score']}/100"
                )

                col3.metric(
                    "Volatilité",
                    f"{analysis['volatility']}%"
                )

                st.progress(
                    analysis["risk_score"] / 100
                )

                st.subheader("🌐 Régime du marché")

                st.info(
                    analysis["market_regime"]
                )

                st.write(
                    "Variation :",
                    f"{analysis['daily_change']}%"
                )

                st.write(
                    "Drawdown :",
                    f"{analysis['drawdown']}%"
                )

                st.write(
                    "Volume relatif :",
                    analysis["volume_ratio"]
                    if analysis["volume_ratio"] is not None
                    else "Indisponible"
                )

                st.subheader("🚨 Détection des anomalies")

                if analysis["anomalies"]:

                    for anomaly in analysis["anomalies"]:
                        st.warning(anomaly)

                else:
                    st.success("Aucune anomalie détectée.")

                st.subheader("🎯 Synthèse NEXUS AI")

                st.write(
                    "Recommandation :",
                    analysis["recommendation"]
                )

                st.caption(
                    "Analyse algorithmique indicative. "
                    "Aucune transaction réelle n'est exécutée."
                )

            else:

                st.error(
                    "Analyse impossible. "
                    "Vérifiez les données historiques."
                )

    else:

        st.error("Aucun actif disponible.")


# ==========================================
# LIVE MARKET DATA
# ==========================================

elif page == "Live Market Data":

    st.header("🌐 LIVE MARKET DATA")

    assets = [
        asset for asset in [
            "Bitcoin",
            "Ethereum",
            "Solana",
            "XRP"
        ]
        if asset in ASSETS
    ]

    if assets:

        asset = st.selectbox(
            "Cryptomonnaie",
            assets,
            key="live_asset"
        )

        if st.button(
            "ACTUALISER LES DONNÉES",
            key="live_refresh"
        ):

            st.cache_data.clear()

        live = get_live_market_data(asset)

        if live is not None:

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Prix actuel",
                    f"{live['price']:,.4f} USD"
                )

                st.metric(
                    "Variation 24h",
                    f"{live['daily_change']:.2f}%"
                    if live.get("daily_change") is not None
                    else "Non disponible"
                )

                st.metric(
                    "Volume",
                    live.get("volume", "Non disponible")
                )

            with col2:

                st.metric(
                    "Plus haut 24h",
                    live.get("high_24h", "Non disponible")
                )

                st.metric(
                    "Plus bas 24h",
                    live.get("low_24h", "Non disponible")
                )

                st.metric(
                    "Transactions",
                    live.get("trades", "Non disponible")
                )

            st.success(
                "Données de marché récupérées."
            )

        else:

            st.error(
                "Données de marché indisponibles."
            )


# ==========================================
# HISTORIQUE
# ==========================================

elif page == "Historique":

    st.header("📚 HISTORIQUE")

    history = load_history() or []

    if history:

        st.dataframe(
            pd.DataFrame(history),
            use_container_width=True
        )

    else:

        st.info(
            "Aucune analyse enregistrée."
        )

    if st.button(
        "ACTUALISER L'HISTORIQUE"
    ):

        st.rerun()

# ==========================================
# NEXUS GLOBAL INTELLIGENCE
# ==========================================

elif page == "NEXUS GLOBAL INTELLIGENCE":

    st.header("🌐 NEXUS GLOBAL INTELLIGENCE")

    st.caption(
        "OBSYDIA NEXUS AI — MULTI-ASSET ANALYSIS ENGINE"
    )

    st.info(
        "Analyse simultanée des 15 cryptomonnaies."
    )

    if st.button(
        "🚀 LANCER L'ANALYSE GLOBALE",
        key="nexus_global_run"
    ):

        results = []

        progress = st.progress(0)

        assets = list(ASSETS.keys())

        with st.spinner(
            "NEXUS AI analyse les marchés..."
        ):

            for index, asset in enumerate(assets):

                try:

                    data = get_market_data(
                        asset,
                        period="1y",
                        interval="1d"
                    )

                    analysis = analyze_intelligence(data)

                    if analysis is not None:

                        results.append({

                            "Actif": asset,

                            "Prix USD": analysis["price"],

                            "Tendance": analysis["trend"],

                            "Signal": analysis["signal"],

                            "Risque": analysis["risk_score"],

                            "Confiance": analysis["confidence"],

                            "RSI": analysis["rsi"],

                            "Volatilité": analysis["volatility"],

                            "Régime": analysis["market_regime"],

                            "Anomalies": analysis["anomaly_count"]

                        })

                except Exception as error:

                    st.warning(
                        f"Erreur sur {asset} : {error}"
                    )

                progress.progress(
                    (index + 1) / len(assets)
                )

        if results:

            df = pd.DataFrame(results)

            st.success(
                f"{len(results)} actifs analysés sur {len(assets)}."
            )

            st.subheader("📊 VUE GLOBALE DU MARCHÉ")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Actifs analysés",
                len(results)
            )

            col2.metric(
                "Risque moyen",
                f"{df['Risque'].mean():.1f}/100"
            )

            col3.metric(
                "Confiance moyenne",
                f"{df['Confiance'].mean():.1f}/100"
            )

            st.subheader("🏆 CLASSEMENT DES ACTIFS")

            st.dataframe(
                df.sort_values(
                    "Confiance",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("🛡️ CLASSEMENT DES RISQUES")

            st.dataframe(
                df.sort_values(
                    "Risque",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("📈 RÉPARTITION DES SIGNAUX")

            st.bar_chart(
                df["Signal"].value_counts()
            )

            st.subheader("🚨 ACTIFS À RISQUE ÉLEVÉ")

            critical = df[
                df["Risque"] >= 70
            ]

            if not critical.empty:

                st.dataframe(
                    critical,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.success(
                    "Aucun actif ne présente un score de risque supérieur ou égal à 70."
                )

            st.caption(
                "Analyses algorithmiques indicatives. "
                "Aucune transaction réelle n'est exécutée."
            )

        else:

            st.error(
                "Aucune analyse disponible. Vérifiez les données de marché."
            )

# ==========================================
# ENREGISTREMENT
# ==========================================

st.markdown("---")

if st.button(
    "ENREGISTRER UNE ANALYSE",
    key="save_analysis"
):

    add_history(
        "Analyse du capital",
        (
            f"Capital : {capital} € | "
            f"Réserve : {reserve_amount} € | "
            f"Disponible : {available_amount} €"
        )
    )

    st.success(
        "Analyse enregistrée."
    )


# ==========================================
# SIGNATURE
# ==========================================

st.markdown("---")

st.caption(
    "OBSYDIA NEXUS AI • VERSION 2.0"
)

st.caption(
    "INTELLIGENCE • PROTECTION • STRATÉGIE"
)
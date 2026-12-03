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
st.set_page_config(
    page_title="OBSYDIA NEXUS AI",
    page_icon="🌑",
    layout="wide"
)

# DESIGN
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

# MÉMOIRE
settings = load_settings()
history = load_history()

# NAVIGATION
menu = ["Dashboard"] + list(MODULES.values()) + ["Historique"]

page = st.sidebar.selectbox("NAVIGATION", menu)

# CAPITAL
st.sidebar.markdown("---")
st.sidebar.subheader("Configuration du capital")

capital = st.sidebar.number_input(
    "Capital total (€)",
    min_value=0.0,
    value=0.0,
    step=10.0,
    key="global_capital"
)

reserve_rate = st.sidebar.slider(
    "Réserve de protection (%)",
    0, 100,
    int(settings.get("reserve_rate", 56)),
    key="global_reserve_rate"
)

reserve_amount = capital * reserve_rate / 100
available_amount = capital - reserve_amount

distribution = {
    "reserve": reserve_amount,
    "available": available_amount
}

reserve_rate = st.sidebar.slider(
    "Réserve de protection (%)",
    0, 100,
    int(settings.get("reserve_rate", 56))
)

if reserve_rate != settings.get("reserve_rate", 56):
    settings["reserve_rate"] = reserve_rate
    save_settings(settings)

distribution = capital_distribution(
    capital,
    reserve_rate / 100
)

st.sidebar.metric("Capital total", f"{capital:.2f} €")
st.sidebar.metric("Réserve", f"{distribution['reserve']:.2f} €")
st.sidebar.metric("Disponible", f"{distribution['available']:.2f} €")

st.sidebar.caption("MODE SIMULATION")

# DASHBOARD
if page == "Dashboard":

    st.header("Tableau de bord central")

    a, b, c = st.columns(3)

    a.metric("Capital", f"{capital:.2f} €")
    b.metric("Réserve", f"{distribution['reserve']:.2f} €")
    c.metric("Disponible", f"{distribution['available']:.2f} €")

    st.progress(reserve_rate / 100)

    st.subheader("Architecture OBSYDIA")

    for number, name in MODULES.items():
        st.write(f"🟢 {number} — {name}")

    st.info("Moteur central opérationnel en mode simulation.")

# CAPITAL GUARDIAN
elif page == "Capital Guardian":

    st.header(page)

    st.metric("Capital total", f"{capital:.2f} €")
    st.metric("Réserve", f"{distribution['reserve']:.2f} €")
    st.metric("Disponible", f"{distribution['available']:.2f} €")

    st.warning("La réserve est une règle de répartition, pas une garantie contre les pertes.")

# RISK GUARDIAN
elif page == "Risk Guardian":

    st.header(page)

    volatility = st.slider("Volatilité", 0, 100, 20)
    drawdown = st.slider("Baisse maximale", 0, 100, 10)
    liquidity = st.slider("Liquidité", 0, 100, 80)

    result = risk_analysis(volatility, drawdown, liquidity)

    st.metric("Score de risque", result["score"])
    st.subheader(result["level"])
    st.warning(result["action"])

# ==================================
# CRASH PREDICTOR
# ==================================

elif page == "Crash Predictor":

    st.header("🚨 CRASH PREDICTOR")

    st.caption(
        "Surveillance des risques de baisse sur les marchés crypto."
    )

    if st.button(
        "LANCER LA DÉTECTION DES RISQUES",
        key="crash_scan_run"
    ):

        crash_results = []

        progress = st.progress(0)
        status = st.empty()

        assets_list = list(ASSETS.keys())
        total = len(assets_list)

        for index, asset in enumerate(assets_list):

            status.write(
                f"Surveillance de {asset} ({index + 1}/{total})..."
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
                            (current / highest) - 1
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
                        alert = "ALERTE CRITIQUE"
                        level = "CRITIQUE"

                    elif score >= 45:
                        alert = "RISQUE ÉLEVÉ"
                        level = "ÉLEVÉ"

                    elif score >= 20:
                        alert = "VIGILANCE"
                        level = "MODÉRÉ"

                    else:
                        alert = "RISQUE FAIBLE"
                        level = "FAIBLE"

                    crash_results.append({
                        "Cryptomonnaie": asset,
                        "Risque": score,
                        "Niveau": level,
                        "Variation 24h (%)": daily_change,
                        "Variation 7j (%)": weekly_change,
                        "Volatilité (%)": volatility,
                        "Baisse depuis le plus haut 20j (%)": round(
                            drawdown, 2
                        ),
                        "Alerte": alert
                    })

            except Exception:
                pass

            progress.progress((index + 1) / total)

        progress.empty()
        status.empty()

        if crash_results:

            crash_df = pd.DataFrame(crash_results)

            crash_df = crash_df.sort_values(
                by="Risque",
                ascending=False
            )

            st.success(
                f"Surveillance terminée : "
                f"{len(crash_results)} actifs analysés."
            )

            st.subheader("🚨 Tableau des risques")

            st.dataframe(
                crash_df,
                use_container_width=True,
                hide_index=True
            )

            average_risk = crash_df["Risque"].mean()

            st.subheader("🌐 Risque global du marché")

            st.metric(
                "Indice moyen de risque",
                f"{average_risk:.1f}/100"
            )

            if average_risk >= 70:
                st.error("ALERTE : risque global critique.")

            elif average_risk >= 45:
                st.warning("Vigilance : risque global élevé.")

            elif average_risk >= 20:
                st.info("Risque global modéré.")

            else:
                st.success("Risque global faible.")

            critical = crash_df[
                crash_df["Niveau"].isin(["CRITIQUE", "ÉLEVÉ"])
            ]

            st.subheader("⚠️ Cryptomonnaies sous surveillance")

            if not critical.empty:

                st.dataframe(
                    critical,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.success(
                    "Aucun actif ne présente actuellement "
                    "un niveau de risque élevé selon ces critères."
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
# ==================================
# AI DECISION ENGINE
# ==================================

elif page == "AI Decision Engine":

    st.header("🧠 AI DECISION ENGINE")

    st.caption(
        "Moteur d'analyse et d'aide à la décision multi-cryptomonnaies."
    )

    st.write(
        "OBSYDIA évalue les tendances, la volatilité "
        "et les variations des actifs."
    )

    if st.button(
        "LANCER L'ANALYSE DÉCISIONNELLE",
        key="decision_engine_run"
    ):

        decisions = []

        progress = st.progress(0)
        status = st.empty()

        assets_list = list(ASSETS.keys())
        total = len(assets_list)

        for index, asset in enumerate(assets_list):

            status.write(
                f"Évaluation de {asset} ({index + 1}/{total})..."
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

                    score = max(0, min(100, score))

                    if score >= 75:
                        decision = "CONFIGURATION FAVORABLE"
                        risk_level = "MODÉRÉ"

                    elif score >= 55:
                        decision = "À SURVEILLER"
                        risk_level = "MODÉRÉ"

                    elif score >= 35:
                        decision = "PRUDENCE"
                        risk_level = "ÉLEVÉ"

                    else:
                        decision = "RISQUE IMPORTANT"
                        risk_level = "ÉLEVÉ"

                    decisions.append({
                        "Cryptomonnaie": asset,
                        "Score": score,
                        "Tendance": trend,
                        "Variation 24h (%)": daily_change,
                        "Variation 7j (%)": weekly_change,
                        "Volatilité (%)": volatility,
                        "Risque": risk_level,
                        "Décision": decision
                    })

            except Exception:
                pass

            progress.progress((index + 1) / total)

        progress.empty()
        status.empty()

        if decisions:

            df_decisions = pd.DataFrame(decisions)

            df_decisions = df_decisions.sort_values(
                by="Score",
                ascending=False
            )

            st.success(
                f"Analyse terminée : {len(decisions)} actifs évalués."
            )

            st.subheader("🏆 Classement décisionnel")

            st.dataframe(
                df_decisions,
                use_container_width=True,
                hide_index=True
            )

            best = df_decisions.iloc[0]

            st.subheader("⭐ Meilleure configuration détectée")

            st.metric(
                best["Cryptomonnaie"],
                f"{best['Score']}/100"
            )

            st.info(
                f"Évaluation : {best['Décision']}"
            )

            st.subheader("🛡️ Gestion des risques")

            risky = df_decisions[
                df_decisions["Risque"] == "ÉLEVÉ"
            ]

            if not risky.empty:
                st.dataframe(
                    risky,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.success("Aucun actif classé en risque élevé.")

            st.caption(
                "Score indicatif basé sur des règles techniques. "
                "Ce moteur ne prédit pas les cours et ne réalise "
                "aucune transaction."
            )

        else:

            st.error(
                "Impossible d'obtenir suffisamment de données "
                "pour effectuer l'analyse."
            )

# SMART RECOVERY
elif page == "Smart Recovery":

    st.header(page)

    loss = st.slider("Perte simulée (%)", 0, 95, 20)

    result = recovery_simulation(capital, loss)

    st.metric(
        "Capital restant",
        f"{result['remaining_capital']:.2f} €"
    )

    if result["recovery_needed_percent"] is not None:
        st.metric(
            "Hausse nécessaire pour récupérer",
            f"{result['recovery_needed_percent']:.2f} %"
        )

# ==================================
# MARKET SCANNER MULTI-ACTIFS
# ==================================

elif page == "Market Scanner":

    st.header("📡 MARKET SCANNER")
    st.caption("Analyse automatique des 15 cryptomonnaies")

    st.write(
        "OBSYDIA compare les tendances, les variations "
        "et la volatilité des différents actifs."
    )

    if st.button(
        "LANCER LE SCAN COMPLET",
        key="scanner_multi_run"
    ):

        results = []

        progress = st.progress(0)
        status = st.empty()

        assets_list = list(ASSETS.keys())
        total_assets = len(assets_list)

        for index, asset_name in enumerate(assets_list):

            status.write(
                f"Analyse de {asset_name} "
                f"({index + 1}/{total_assets})..."
            )

            try:
                data = get_market_data(
                    asset_name,
                    period="3mo",
                    interval="1d"
                )

                analysis = analyze_market(data)

                if analysis is not None:

                    live_data = get_live_market_data(
                        asset_name
                    )

                    price = (
                        live_data["price"]
                        if live_data is not None
                        else analysis["price"]
                    )

                    change_24h = (
                        live_data["daily_change"]
                        if live_data is not None
                        and live_data.get("daily_change") is not None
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
                        "Cryptomonnaie": asset_name,
                        "Prix USD": round(price, 4),
                        "Variation 24h (%)": round(change_24h, 2),
                        "Variation 7j (%)": analysis["weekly_change"],
                        "Volatilité (%)": volatility,
                        "Tendance": trend,
                        "Signal": signal
                    })

            except Exception:
                pass

            progress.progress(
                (index + 1) / total_assets
            )

        status.empty()
        progress.empty()

        if results:

            df = pd.DataFrame(results)

            df = df.sort_values(
                by="Variation 7j (%)",
                ascending=False
            )

            st.success(
                f"Scan terminé : {len(results)} actifs analysés sur {total_assets}."
            )

            st.subheader("🏆 Classement des cryptomonnaies")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("📈 Meilleure performance sur 7 jours")

            best = df.iloc[0]

            st.metric(
                best["Cryptomonnaie"],
                f"{best['Variation 7j (%)']:.2f}%"
            )

            st.subheader("⚠️ Actifs présentant un risque élevé")

            risky = df[
                df["Signal"] == "RISQUE ÉLEVÉ"
            ]

            if not risky.empty:
                st.dataframe(
                    risky,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("Aucun actif classé en risque élevé.")

            st.caption(
                "Analyse indicative basée sur les données historiques "
                "et les prix Coinbase disponibles. "
                "Aucune prédiction ni transaction automatique."
            )

        else:

            st.error(
                "Aucune donnée exploitable. "
                "Vérifiez la connexion aux fournisseurs de données."
            )
# PORTFOLIO MANAGER
elif page == "Portfolio Manager":

    st.header(page)

    st.metric("Réserve", f"{distribution['reserve']:.2f} €")
    st.metric("Disponible", f"{distribution['available']:.2f} €")

    st.info("Aucun portefeuille réel connecté.")

# VOLATILITY MONITOR
elif page == "Volatility Monitor":

    st.header(page)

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

    st.header(page)

    trend = st.selectbox(
        "Tendance simulée",
        ["HAUSSIÈRE", "BAISSIÈRE", "LATÉRALE"]
    )

    st.info(trend)

# LIQUIDITY WATCH
elif page == "Liquidity Watch":

    st.header(page)

    liquidity = st.slider("Liquidité simulée", 0, 100, 75)

    st.metric("Indice de liquidité", liquidity)

# LOSS CONTROLLER
elif page == "Loss Controller":

    st.header(page)

    limit = st.slider("Limite de perte (%)", 1, 50, 10)

    st.metric("Limite configurée", f"{limit}%")

# PROFIT PROTECTOR
elif page == "Profit Protector":

    st.header(page)

    profit = st.number_input("Gain simulé (€)", min_value=0.0)

    protection = profit * 0.50

    st.metric("Gain simulé", f"{profit:.2f} €")
    st.metric("Part mise en réserve", f"{protection:.2f} €")

# ENTRY ANALYZER
elif page == "Entry Analyzer":

    st.header(page)

    st.info("En attente de données de marché.")

# EXIT ANALYZER
elif page == "Exit Analyzer":

    st.header(page)

    st.info("En attente de données de marché.")

# STRATEGY SIMULATOR
elif page == "Strategy Simulator":

    st.header(page)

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

    st.header(page)

    status = system_status()

    for key, value in status.items():
        st.write(f"**{key} :** {value}")

# HISTORIQUE
elif page == "Historique":

    st.header(page)

    history = load_history()

    if history:
        st.dataframe(
            pd.DataFrame(history),
            use_container_width=True
        )
    else:
        st.info("Aucune analyse enregistrée pour le moment.")

    if st.button("Actualiser l'historique"):
        st.rerun()

# ENREGISTREMENT D'UNE SESSION
st.markdown("---")

if st.button("Enregistrer une analyse"):

    add_history(
        "Analyse du capital",
        f"Capital : {capital} € | Réserve : {distribution['reserve']} € | Disponible : {distribution['available']} €"
    )

    st.success("Analyse enregistrée.")

st.caption("OBSYDIA NEXUS AI • VERSION 1.0 • SIMULATION")
# ==================================
# CRASH PREDICTOR
# ==================================

st.markdown("---")
st.header("📉 CRASH PREDICTOR")

st.write("Analyse préventive des risques de chute du marché.")

risk_level = st.selectbox(
    "Niveau de volatilité",
    ["Faible", "Modérée", "Élevée", "Extrême"]
)

if risk_level == "Faible":
    crash_risk = 15
elif risk_level == "Modérée":
    crash_risk = 35
elif risk_level == "Élevée":
    crash_risk = 65
else:
    crash_risk = 90

st.metric("Indice de risque simulé", f"{crash_risk}%")

if crash_risk >= 80:
    st.error("Risque simulé extrême : prudence.")
elif crash_risk >= 60:
    st.warning("Risque simulé élevé.")
else:
    st.success("Risque simulé modéré ou faible.")
    
   # ==================================
# RISK GUARDIAN
# ==================================

st.markdown("---")
st.header("🛡️ RISK GUARDIAN")

st.write("Système de protection et de gestion du capital.")

reserve_amount = capital * reserve_rate / 100
available_amount = capital - reserve_amount

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Capital protégé",
        f"{reserve_amount:.2f} €"
    )

with col2:
    st.metric(
        "Capital disponible",
        f"{available_amount:.2f} €"
    )

st.progress(reserve_rate / 100)

st.success("Réserve de sécurité calculée.")

st.caption(
    "Protection simulée : aucune transaction réelle."
)

# ==================================
# AI MARKET INTELLIGENCE
# ==================================

st.markdown("---")
st.header("🧠 AI MARKET INTELLIGENCE")

st.write(
    "Analyse du marché basée sur les données historiques "
    "et les prix réels disponibles."
)

market_assets = [
    "Bitcoin",
    "Ethereum",
    "Solana",
    "XRP"
]

selected_market_asset = st.selectbox(
    "Cryptomonnaie à analyser",
    market_assets,
    key="ai_market_asset"
)

if st.button(
    "Lancer l'analyse du marché",
    key="run_ai_market_analysis"
):

    with st.spinner("Analyse des données en cours..."):

        live_data = get_live_market_data(
            selected_market_asset
        )

        historical_data = get_market_data(
            selected_market_asset,
            period="3mo",
            interval="1d"
        )

        analysis = analyze_market(historical_data)

    st.markdown("### Résultat de l'analyse")

    if live_data is not None:

        st.metric(
            "Prix actuel",
            f"{live_data['price']:,.2f} USD"
        )

        st.metric(
            "Variation 24 h",
            (
                f"{live_data['daily_change']:.2f}%"
                if live_data.get("daily_change") is not None
                else "Non disponible"
            )
        )

    else:
        st.warning("Prix actuel indisponible.")

    if analysis is not None:

        trend = analysis["trend"]
        volatility = analysis["volatility"]

        st.metric(
            "Tendance détectée",
            trend
        )

        st.metric(
            "Variation sur 7 jours",
            f"{analysis['weekly_change']:.2f}%"
        )

        st.metric(
            "Volatilité historique",
            f"{volatility:.2f}%"
        )

        if trend == "HAUSSIÈRE" and volatility < 5:
            signal = "POSITIF"

        elif trend == "BAISSIÈRE" and volatility >= 5:
            signal = "RISQUE ÉLEVÉ"

        elif trend == "BAISSIÈRE":
            signal = "NÉGATIF"

        else:
            signal = "NEUTRE"

        st.metric(
            "Signal du marché",
            signal
        )

        st.success(
            "Analyse effectuée à partir des données disponibles."
        )

    else:

        st.warning(
            "Données historiques insuffisantes "
            "pour effectuer l'analyse."
        )

st.caption(
    "OBSYDIA NEXUS AI • Analyse indicative. "
    "Aucune prédiction ni transaction automatique."
)
# ==================================
# SMART RECOVERY
# ==================================

st.markdown("---")
st.header("⚡ SMART RECOVERY")

st.write("Système intelligent de récupération du capital.")

initial_capital = st.number_input(
    "Capital initial (€)",
    min_value=0.0,
    value=1000.0,
    step=100.0,
    key="recovery_initial"
)

current_capital = st.number_input(
    "Capital actuel (€)",
    min_value=0.0,
    value=800.0,
    step=50.0,
    key="recovery_current"
)

if initial_capital > 0:

    loss = max(0, initial_capital - current_capital)

    recovery_percentage = (
        current_capital / initial_capital
    ) * 100

    recovery_needed = max(0, initial_capital - current_capital)

    st.markdown("### Analyse de récupération")

    st.metric("Perte constatée", f"{loss:.2f} €")

    st.metric(
        "Capital restant",
        f"{current_capital:.2f} €"
    )

    st.metric(
        "Capital à récupérer",
        f"{recovery_needed:.2f} €"
    )

    st.metric(
        "Capital conservé",
        f"{recovery_percentage:.1f}%"
    )

    if loss > 0:
        st.warning(
            "Une récupération progressive est nécessaire."
        )
    else:
        st.success(
            "Capital initial préservé."
        )

    st.caption(
        "SMART RECOVERY • Simulation uniquement."
    )

else:
    st.info("Saisissez un capital initial supérieur à zéro.")
    # ==========================================
# LIVE MARKET DATA - COINBASE
# ==========================================

st.divider()
st.header("🌐 LIVE MARKET DATA")

live_assets = [
    "Bitcoin",
    "Ethereum",
    "Solana",
    "XRP"
]

selected_asset = st.selectbox(
    "Sélectionner une cryptomonnaie",
    live_assets,
    key="live_market_asset"
)

if st.button("Actualiser les données", key="refresh_live_market"):
    st.cache_data.clear()

live_data = get_live_market_data(selected_asset)


def format_market_value(value, decimals=2, suffix=""):
    if value is None:
        return "Non disponible"

    return f"{value:,.{decimals}f}{suffix}"


if live_data is not None:

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Prix actuel",
            format_market_value(
                live_data.get("price"),
                4,
                " USD"
            )
        )

        st.metric(
            "Variation 24 h",
            format_market_value(
                live_data.get("daily_change"),
                2,
                "%"
            )
        )

        st.metric(
            "Volume échangé",
            format_market_value(
                live_data.get("volume")
            )
        )

    with col2:

        st.metric(
            "Plus haut 24 h",
            format_market_value(
                live_data.get("high_24h"),
                4,
                " USD"
            )
        )

        st.metric(
            "Plus bas 24 h",
            format_market_value(
                live_data.get("low_24h"),
                4,
                " USD"
            )
        )

        st.metric(
            "Nombre de transactions",
            format_market_value(
                live_data.get("trades"),
                0
            )
        )

    st.success("Connexion Coinbase opérationnelle.")

    st.caption(
        f"Source : {live_data.get('source', 'Coinbase')} "
        "• Actualisation automatique toutes les 60 secondes."
    )

else:

    st.error(
        "Données Coinbase indisponibles. "
        "Veuillez réessayer."
    )
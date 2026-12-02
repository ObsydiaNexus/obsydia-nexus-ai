import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="OBSYDIA NEXUS AI",
    page_icon="🌌",
    layout="wide"
)

# CONFIGURATION
st.title("🌌 OBSYDIA NEXUS AI")
st.caption("Advanced Financial Intelligence System")

st.sidebar.title("NEXUS CONTROL")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Risk Guardian",
        "Crash Predictor",
        "AI Decision Engine",
        "Smart Recovery",
        "Market Scanner",
        "Capital Optimizer",
        "Historique"
    ]
)

capital = st.sidebar.number_input(
    "Capital initial (€)",
    min_value=0.0,
    value=100.0,
    step=10.0
)

protection = 0.56
reserve = capital * protection
trading = capital - reserve

if "history" not in st.session_state:
    st.session_state.history = []

# DASHBOARD
if page == "Dashboard":

    st.header("Tableau de bord")

    a, b, c = st.columns(3)

    a.metric("Capital total", f"{capital:.2f} €")
    b.metric("Capital protégé", f"{reserve:.2f} €")
    c.metric("Capital trading", f"{trading:.2f} €")

    st.divider()

    st.subheader("Allocation du capital")

    st.progress(56)

    st.write("🛡️ Réserve de sécurité : 56 %")
    st.write("📈 Capital de trading : 44 %")

    st.info("Système actuellement en mode simulation.")

# RISK GUARDIAN
elif page == "Risk Guardian":

    st.header("🛡️ Risk Guardian")

    st.metric("Capital protégé", f"{reserve:.2f} €")
    st.metric("Capital exposé", f"{trading:.2f} €")

    st.success("Réserve de sécurité calculée.")

    st.warning(
        "La protection comptable ne garantit pas "
        "la protection contre les pertes de marché."
    )

# CRASH PREDICTOR
elif page == "Crash Predictor":

    st.header("📉 Crash Predictor")

    st.write("Simulation des conditions du marché.")

    baisse = st.slider(
        "Variation du marché (%)",
        -50, 50, 0
    )

    volatilite = st.slider(
        "Volatilité simulée (%)",
        0, 100, 20
    )

    momentum = st.slider(
        "Pression vendeuse (%)",
        0, 100, 30
    )

    score = min(
        100,
        max(
            0,
            int(
                max(0, -baisse) * 0.8
                + volatilite * 0.35
                + momentum * 0.45
            )
        )
    )

    st.metric("Indice de risque simulé", f"{score}/100")

    if score >= 70:
        st.error("RISQUE ÉLEVÉ")
    elif score >= 40:
        st.warning("VIGILANCE")
    else:
        st.success("RISQUE FAIBLE")

    st.caption(
        "Indice expérimental basé sur les valeurs saisies. "
        "Ce n'est pas une prédiction réelle du marché."
    )

# AI DECISION ENGINE
elif page == "AI Decision Engine":

    st.header("🧠 AI Decision Engine")

    st.write("Moteur de décision expérimental.")

    risque = st.slider(
        "Niveau de risque estimé",
        0, 100, 30
    )

    if risque >= 70:
        st.error("Décision simulée : suspendre les nouvelles expositions.")
    elif risque >= 40:
        st.warning("Décision simulée : surveiller le marché.")
    else:
        st.success("Décision simulée : conditions de risque limité.")

# SMART RECOVERY
elif page == "Smart Recovery":

    st.header("♻️ Smart Recovery")

    chute = st.slider(
        "Baisse du capital (%)",
        0, 95, 20
    )

    restant = capital * (1 - chute / 100)

    if restant > 0:
        recuperation = (capital / restant - 1) * 100
    else:
        recuperation = 0

    st.metric("Capital restant", f"{restant:.2f} €")
    st.metric(
        "Hausse nécessaire pour récupérer",
        f"{recuperation:.2f} %"
    )

# MARKET SCANNER
elif page == "Market Scanner":

    st.header("🔎 Market Scanner")

    st.write("Suivi manuel des actifs financiers.")

    actif = st.selectbox(
        "Actif à analyser",
        ["Bitcoin", "Ethereum", "Solana", "BNB", "XRP"]
    )

    st.info(f"Actif sélectionné : {actif}")

    st.warning(
        "Les données de marché en direct ne sont pas encore connectées."
    )

# CAPITAL OPTIMIZER
elif page == "Capital Optimizer":

    st.header("💰 Capital Optimizer")

    taux = st.slider(
        "Rendement hypothétique (%)",
        0, 100, 5
    )

    resultat = trading * taux / 100

    st.metric(
        "Gain théorique",
        f"{resultat:.2f} €"
    )

    st.metric(
        "Capital après simulation",
        f"{capital + resultat:.2f} €"
    )

    st.caption("Simulation théorique, sans rendement garanti.")

# HISTORIQUE
elif page == "Historique":

    st.header("📜 Historique")

    if st.button("Enregistrer cette simulation"):
        st.session_state.history.append({
            "Capital": capital,
            "Réserve": reserve,
            "Trading": trading
        })

    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Aucune simulation enregistrée.")

st.divider()

st.caption(
    "OBSYDIA NEXUS AI | Financial Intelligence "
    "& Capital Protection | Simulation Mode"
)
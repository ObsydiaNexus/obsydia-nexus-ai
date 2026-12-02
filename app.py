import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="OBSYDIA NEXUS AI",
    page_icon="🌌",
    layout="wide"
)

st.title("🌌 OBSYDIA NEXUS AI")
st.caption("Advanced Financial Intelligence System")

st.sidebar.title("NEXUS CONTROL")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Risk Guardian", "Crash Detector", "Capital Recovery"]
)

st.sidebar.divider()

capital = st.sidebar.number_input(
    "Capital initial (€)",
    min_value=0.0,
    value=100.0,
    step=10.0
)

protection = 0.56
capital_protege = capital * protection
capital_trading = capital - capital_protege

if page == "Dashboard":

    st.header("Tableau de bord")

    col1, col2, col3 = st.columns(3)

    col1.metric("Capital total", f"{capital:.2f} €")
    col2.metric("Capital protégé", f"{capital_protege:.2f} €")
    col3.metric("Capital trading", f"{capital_trading:.2f} €")

    st.divider()

    st.subheader("Allocation du capital")

    st.progress(56)

    st.write("🛡️ Réserve de sécurité : 56 %")
    st.write("📈 Capital disponible : 44 %")

    st.info("OBSYDIA fonctionne actuellement en mode simulation.")

elif page == "Risk Guardian":

    st.header("🛡️ Risk Guardian")

    st.write("Protection préventive du capital.")

    st.metric("Capital protégé", f"{capital_protege:.2f} €")

    st.metric("Réserve de sécurité", "56 %")

    st.success("Réserve calculée. Aucune transaction réelle.")

elif page == "Crash Detector":

    st.header("📉 Crash Detector")

    chute = st.slider(
        "Simuler une baisse du marché (%)",
        0, 100, 10
    )

    perte = capital_trading * chute / 100

    st.metric("Perte simulée", f"{perte:.2f} €")

    if chute >= 30:
        st.error("RISQUE ÉLEVÉ : protection renforcée recommandée.")
    elif chute >= 15:
        st.warning("Attention : volatilité importante.")
    else:
        st.success("Risque limité dans cette simulation.")

elif page == "Capital Recovery":

    st.header("♻️ Capital Recovery")

    st.write("Simulation de récupération après une baisse.")

    chute = st.slider(
        "Baisse du capital (%)",
        0, 90, 20
    )

    valeur = capital * (1 - chute / 100)

    if valeur > 0:
        recuperation = (capital / valeur - 1) * 100
    else:
        recuperation = 0

    st.metric("Capital après baisse", f"{valeur:.2f} €")
    st.metric(
        "Hausse nécessaire pour revenir au départ",
        f"{recuperation:.2f} %"
    )

st.divider()

st.caption("OBSYDIA NEXUS AI — Financial Intelligence & Capital Protection")
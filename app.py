import streamlit as st

st.set_page_config(
    page_title="OBSYDIA NEXUS AI",
    page_icon="🌌",
    layout="wide"
)

st.title("OBSYDIA NEXUS AI")
st.subheader("Intelligence artificielle financière")

st.markdown("---")

st.metric("Capital disponible", "0,00 €")
st.metric("Capital protégé", "0,00 €")

st.info("Système initialisé. En attente de données de marché.")

st.sidebar.title("Navigation")
st.sidebar.write("Tableau de bord")
st.sidebar.write("Risk Guardian")
st.sidebar.write("Analyse IA")
st.sidebar.write("Gestion du capital")
st.sidebar.write("Historique")
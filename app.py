import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint
from scipy.signal import sawtooth, butter, filtfilt

# Basic page configuration (must be the first Streamlit command)
st.set_page_config(page_title="Electromagnetics & Circuit Simulation", page_icon="⚡", layout="wide")

st.title("⚡ Interactive Simulation Platform for Electromagnetics and Electronic Circuits")
st.markdown("This web page provides interactive physical simulations for RLC series circuits, AC-DC full-wave rectifiers with capacitor filters, and DC-AC PWM inverters. Please adjust the parameters using the sliders on the left.")

# Create three tabs for different simulations
tab1, tab2, tab3 = st.tabs(["💡 RLC Series Circuit", "🔌 AC-DC Conversion", "⚡ DC-AC Inverter"])

# ==========================================
# Tab 1: RLC Circuit Step Response
# ==========================================
with tab1:
    st.header("RLC Series Circuit Step Response")
    
    col1, col2 = st.columns([1, 3]) # Split layout: controls on the left, charts on the right
    
    with col1:
        st.subheader("Parameter Settings")
        R = st.slider("Resistance R (Ω)", 1.0, 200.0, 10.0, 1.0)
        L = st.slider("Inductance L (H)", 0.01, 1.0, 0.1, 0.01)
        C = st.slider("Capacitance C (F)", 0.0001, 0.01, 0.001, 0.0001, format="%.4f")
        V = st.slider("Input Voltage V (V)", 1.0, 24.0, 5.0, 1.0)

    with col2:
        # Define the system of differential equations for the RLC circuit
        def rlc_circuit(y, t, R, L, C, V):
            q, I

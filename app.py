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
            q, I = y  
            dqdt = I
            dIdt = (V - R*I - q/C) / L
            return [dqdt, dIdt]

        t = np.linspace(0, 0.1, 1500)
        solution = odeint(rlc_circuit, [0.0, 0.0], t, args=(R, L, C, V))
        I = solution[:, 1]
        V_C = solution[:, 0] / C
        
        # Calculate damping status
        alpha = R / (2 * L)
        omega_0 = 1 / np.sqrt(L * C)
        if alpha < omega_0:
            status = "Underdamped"
        elif alpha > omega_0:
            status = "Overdamped"
        else:
            status = "Critically Damped"

        # Plotting
        fig1, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5), sharex=True)
        fig1.suptitle(f'Current Status: {status}', fontweight='bold')
        
        ax1.plot(t, I, 'b-', label='Current I(t)')
        ax1.set_ylabel('Current (A)')
        ax1.grid(True)
        ax1.legend()
        
        ax2.plot(t, V_C, 'r-', label='Capacitor Voltage Vc(t)')
        ax2.axhline(y=V, color='k', linestyle=':', label='Target Voltage')
        ax2.set_xlabel('Time (s)')
        ax2.set_ylabel('Voltage (V)')
        ax2.grid(True)
        ax2.legend()
        
        st.pyplot(fig1)

# ==========================================
# Tab 2: AC-DC Conversion (Rectifier & Filter)
# ==========================================
with tab2:
    st.header("AC-DC Full-Wave Rectifier and Capacitor Filter")
    
    col1, col2 = st.columns([1, 3])
    with col1:
        st.subheader("Parameter Settings")
        C_uF = st.slider("Capacitance (uF)", 1.0, 500.0, 50.0, 1.0)
        R_ohm = st.slider("Load Resistance (Ohm)", 10.0, 1000.0, 100.0, 10.0)

    with col2:
        t_ac = np.linspace(0, 0.05, 2000)
        # AC Input (60Hz)
        V_in = 110.0 * np.sin(2 * np.pi * 60.0 * t_ac)
        # Full-wave rectification (Absolute value)
        V_rect = np.abs(V_in)
        
        # Capacitor filtering simulation
        V_out = np.zeros_like(t_ac)
        V_out[0] = V_rect[0]
        dt = t_ac[1] - t_ac[0]
        Cap = C_uF * 1e-6
        for i in range(1, len(t_ac)):
            # Discharge equation: V = V0 * e^(-t/RC)
            V_discharge = V_out[i-1] * np.exp(-dt / (R_ohm * Cap))
            V_out[i] = max(V_rect[i], V_discharge)

        # Plotting
        fig2, ax = plt.subplots(figsize=(8, 4))
        ax.plot(t_ac * 1000, V_in, 'gray', linestyle=':', label='AC Input')
        ax.plot(t_ac * 1000, V_rect, 'orange', alpha=0.5, label='Full-Wave Rectified')
        ax.plot(t_ac * 1000, V_out, 'red', linewidth=2, label='DC Output (Filtered)')
        ax.set_xlabel('Time (ms)')
        ax.set_ylabel('Voltage (V)')
        ax.grid(True)
        ax.legend()
        st.pyplot(fig2)

# ==========================================
# Tab 3: DC-AC Inverter (PWM)
# ==========================================
with tab3:
    st.header("DC-AC Inverter (PWM Strategy)")
    
    col1, col2 = st.columns([1, 3])
    with col1:
        st.subheader("Parameter Settings")
        f_sw = st.slider("Switching Frequency (Hz)", 300, 5000, 1000, 100)
        M = st.slider("Modulation Index", 0.1, 1.0, 0.8, 0.05)

    with col2:
        t_dc = np.linspace(0, 0.04, 5000)
        # Reference Sine Wave (60Hz)
        V_ref = M * np.sin(2 * np.pi * 60.0 * t_dc)
        # Carrier Triangle Wave
        V_tri = sawtooth(2 * np.pi * f_sw * t_dc, width=0.5)
        # PWM Generation
        V_pwm = np.where(V_ref >= V_tri, 100.0, -100.0)
        
        # Simulate LC Low-pass Filter using digital Butterworth filter
        nyq = 0.5 * (len(t_dc) / 0.04)
        b, a = butter(2, (60.0 * 4) / nyq, btype='low')
        V_filtered = filtfilt(b, a, V_pwm)

        # Plotting
        fig3, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5), sharex=True)
        ax1.plot(t_dc * 1000, V_pwm, 'b-', label='PWM Raw Output')
        ax1.set_ylabel('Voltage (V)')
        ax1.grid(True)
        ax1.legend(loc='upper right')
        
        ax2.plot(t_dc * 1000, V_filtered, 'r-', linewidth=2, label='Filtered AC Output')
        ax2.set_xlabel('Time (ms)')
        ax2.set_ylabel('Voltage (V)')
        ax2.grid(True)
        ax2.legend(loc='upper right')
        st.pyplot(fig3)

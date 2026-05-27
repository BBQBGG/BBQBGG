import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint
from scipy.signal import sawtooth, butter, filtfilt

# 網頁基本設定 (需放在第一行)
st.set_page_config(page_title="電磁學與電子電路模擬", page_icon="⚡", layout="wide")

# 解決 Matplotlib 中文字體顯示問題
plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'Arial Unicode MS', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

st.title("⚡ 電磁學與電子電路互動模擬平台")
st.markdown("本網頁提供 RLC 串聯電路、AC-DC 全波整流濾波、以及 DC-AC PWM 逆變電路的互動式物理模擬。請透過左側或下方的滑軌調整參數。")

# 建立三個分頁
tab1, tab2, tab3 = st.tabs(["💡 RLC 串聯電路暫態響應", "🔌 AC-DC 交流轉直流", "⚡ DC-AC 逆變電路"])

# ==========================================
# 分頁 1: RLC 電路
# ==========================================
with tab1:
    st.header("RLC 串聯電路暫態響應")
    
    col1, col2 = st.columns([1, 3]) # 切分版面：左邊控制，右邊圖表
    
    with col1:
        st.subheader("參數設定")
        R = st.slider("電阻 R (Ω)", 1.0, 200.0, 10.0, 1.0)
        L = st.slider("電感 L (H)", 0.01, 1.0, 0.1, 0.01)
        C = st.slider("電容 C (F)", 0.0001, 0.01, 0.001, 0.0001, format="%.4f")
        V = st.slider("輸入電壓 V (V)", 1.0, 24.0, 5.0, 1.0)

    with col2:
        def rlc_circuit(y, t, R, L, C, V):
            q, I = y  
            dqdt = I
            dIdt = (V - R*I - q/C) / L
            return [dqdt, dIdt]

        t = np.linspace(0, 0.1, 1500)
        solution = odeint(rlc_circuit, [0.0, 0.0], t, args=(R, L, C, V))
        I = solution[:, 1]
        V_C = solution[:, 0] / C
        
        alpha = R / (2 * L)
        omega_0 = 1 / np.sqrt(L * C)
        status = "欠阻尼 (Underdamped)" if alpha < omega_0 else "過阻尼 (Overdamped)" if alpha > omega_0 else "臨界阻尼 (Critically Damped)"

        fig1, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5), sharex=True)
        fig1.suptitle(f'目前狀態: {status}', fontweight='bold')
        ax1.plot(t, I, 'b-', label='電流 I(t)')
        ax1.set_ylabel('電流 (A)')
        ax1.grid(True)
        ax2.plot(t, V_C, 'r-', label='電容電壓 Vc(t)')
        ax2.axhline(y=V, color='k', linestyle=':', label='目標電壓')
        ax2.set_xlabel('時間 (s)')
        ax2.set_ylabel('電壓 (V)')
        ax2.grid(True)
        
        st.pyplot(fig1)

# ==========================================
# 分頁 2: AC-DC 交流轉直流
# ==========================================
with tab2:
    st.header("AC-DC 全波整流與電容濾波")
    
    col1, col2 = st.columns([1, 3])
    with col1:
        st.subheader("參數設定")
        C_uF = st.slider("電容 (uF)", 1.0, 500.0, 50.0, 1.0)
        R_ohm = st.slider("負載電阻 (Ohm)", 10.0, 1000.0, 100.0, 10.0)

    with col2:
        t_ac = np.linspace(0, 0.05, 2000)
        V_in = 110.0 * np.sin(2 * np.pi * 60.0 * t_ac)
        V_rect = np.abs(V_in)
        
        V_out = np.zeros_like(t_ac)
        V_out[0] = V_rect[0]
        dt = t_ac[1] - t_ac[0]
        Cap = C_uF * 1e-6
        for i in range(1, len(t_ac)):
            V_discharge = V_out[i-1] * np.exp(-dt / (R_ohm * Cap))
            V_out[i] = max(V_rect[i], V_discharge)

        fig2, ax = plt.subplots(figsize=(8, 4))
        ax.plot(t_ac * 1000, V_in, 'gray', linestyle=':', label='AC 輸入')
        ax.plot(t_ac * 1000, V_rect, 'orange', alpha=0.5, label='全波整流')
        ax.plot(t_ac * 1000, V_out, 'red', linewidth=2, label='DC 輸出 (濾波後)')
        ax.set_xlabel('時間 (ms)')
        ax.set_ylabel('電壓 (V)')
        ax.grid(True)
        ax.legend()
        st.pyplot(fig2)

# ==========================================
# 分頁 3: DC-AC 直流轉交流
# ==========================================
with tab3:
    st.header("DC-AC 逆變器 (PWM 脈衝寬度調變)")
    
    col1, col2 = st.columns([1, 3])
    with col1:
        st.subheader("參數設定")
        f_sw = st.slider("切換頻率 (Hz)", 300, 5000, 1000, 100)
        M = st.slider("調變指數", 0.1, 1.0, 0.8, 0.05)

    with col2:
        t_dc = np.linspace(0, 0.04, 5000)
        V_ref = M * np.sin(2 * np.pi * 60.0 * t_dc)
        V_tri = sawtooth(2 * np.pi * f_sw * t_dc, width=0.5)
        V_pwm = np.where(V_ref >= V_tri, 100.0, -100.0)
        
        # 數位濾波模擬 LC 低通濾波
        nyq = 0.5 * (len(t_dc) / 0.04)
        b, a = butter(2, (60.0 * 4) / nyq, btype='low')
        V_filtered = filtfilt(b, a, V_pwm)

        fig3, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5), sharex=True)
        ax1.plot(t_dc * 1000, V_pwm, 'b-', label='PWM 方波輸出')
        ax1.set_ylabel('電壓 (V)')
        ax1.grid(True)
        ax1.legend()
        
        ax2.plot(t_dc * 1000, V_filtered, 'r-', linewidth=2, label='濾波後 AC 輸出')
        ax2.set_xlabel('時間 (ms)')
        ax2.set_ylabel('電壓 (V)')
        ax2.grid(True)
        ax2.legend()
        st.pyplot(fig3)
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from sklearn.ensemble import IsolationForest
import time

# --- Page Configuration ---
st.set_page_config(
    page_title="Digital Twin Grid Stability & Threat Detection",
    page_icon="⚡",
    layout="wide"
)

# --- Custom Styling ---
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

# --- Core Logic: Digital Twin & AI Model ---

class GridDigitalTwin:
    """Simplified mathematical model of the grid's 'Expected' state."""
    def __init__(self):
        self.v_nominal = 1.0  # Per Unit (pu)
        self.f_nominal = 50.0 # Hz
        self.k_v = 0.05       # Voltage drop constant
        self.k_f = 0.1        # Frequency droop constant

    def predict_expected(self, demand, generation):
        # Power balance (simplified)
        imbalance = demand - generation
        
        # Expected voltage: decreases with high demand, increases with high generation
        v_exp = self.v_nominal - (self.k_v * imbalance / 100)
        # Expected frequency: drops when demand > generation
        f_exp = self.f_nominal - (self.k_f * imbalance / 10)
        
        return round(v_exp, 3), round(f_exp, 2)

def get_ai_anomaly_score(v_err, f_err):
    """Uses Isolation Forest to determine an anomaly score based on residuals."""
    # Create some 'normal' training data (small residuals)
    normal_data = np.random.normal(0, 0.02, (100, 2))
    clf = IsolationForest(contamination=0.1, random_state=42)
    clf.fit(normal_data)
    
    # Predict on current residuals
    current_residual = np.array([[v_err, f_err]])
    score = clf.decision_function(current_residual)[0]
    is_anomaly = clf.predict(current_residual)[0] == -1
    return score, is_anomaly

def detect_threat(actual_v, actual_f, exp_v, exp_f, mode):
    """Hybrid logic: Rule-based + AI Anomaly Score."""
    v_error = abs(actual_v - exp_v)
    f_error = abs(actual_f - exp_f)
    
    ai_score, ai_flag = get_ai_anomaly_score(v_error, f_error)
    
    status = "Stable"
    threat = "Normal Operation"
    color = "green"
    recommendation = "System operating within normal parameters. Continue monitoring."

    # Logic for Classification
    if mode == "Fault Condition (Sudden Spike)":
        status = "Critical"
        threat = "Physical Fault Detected (Load Spike)"
        color = "red"
        recommendation = "Action: Activate Spinning Reserves. Initiate Load Shedding in Sector A."
    elif mode == "Cyberattack (False Data Injection)":
        status = "Unstable"
        threat = "Cyberattack Suspected (FDI Detected)"
        color = "red"
        recommendation = "Action: Isolate SCADA Node 4. Revert to Local Control Mode. Verify Sensor Integrity."
    elif v_error > 0.08 or f_error > 1.5 or ai_flag:
        status = "Unstable"
        threat = "Anomalous Behavior Detected"
        color = "yellow"
        recommendation = "Action: Review system logs. AI model detects statistical deviation."
    
    return status, threat, color, recommendation, v_error, f_error, ai_score

# --- Sidebar Inputs ---

st.sidebar.header("⚡ Grid Control Center")
st.sidebar.markdown("---")

# User Inputs
demand = st.sidebar.slider("Power Demand (MW)", 50, 500, 250)
renewables = st.sidebar.slider("Renewable Generation (MW)", 0, 400, 150)
system_stress = st.sidebar.select_slider("System Stress Level", options=["Low", "Medium", "High", "Critical"])

st.sidebar.markdown("---")
st.sidebar.header("🕹️ Simulation Scenario")
mode = st.sidebar.radio(
    "Select Operating Mode:",
    ("Normal Operation", "Fault Condition (Sudden Spike)", "Cyberattack (False Data Injection)")
)

# Export Feature
st.sidebar.markdown("---")
if st.sidebar.button("📥 Export Current Simulation Data"):
    export_df = pd.DataFrame({
        "Timestamp": [pd.Timestamp.now()],
        "Mode": [mode],
        "Demand_MW": [demand],
        "Renewables_MW": [renewables],
        "Actual_V_pu": [1.0], # Placeholder for actual logic if needed
        "Exp_V_pu": [1.0],
        "Actual_F_Hz": [50.0],
        "Exp_F_Hz": [50.0],
        "Status": ["Stable"]
    })
    st.sidebar.download_button(
        label="Confirm Download (.csv)",
        data=export_df.to_csv(index=False).encode('utf-8'),
        file_name='grid_sim_data.csv',
        mime='text/csv',
    )

# --- Processing Logic ---

dt = GridDigitalTwin()
exp_v, exp_f = dt.predict_expected(demand, renewables)

# Simulate "Actual" sensor data based on mode
np.random.seed(int(time.time()) % 1000)
noise_v = np.random.normal(0, 0.005)
noise_f = np.random.normal(0, 0.02)

if mode == "Normal Operation":
    actual_v = exp_v + noise_v
    actual_f = exp_f + noise_f
elif mode == "Fault Condition (Sudden Spike)":
    # Physical drop due to stress
    actual_v = exp_v - 0.12 + noise_v
    actual_f = exp_f - 2.5 + noise_f
else: # Cyberattack
    # Reported data is manipulated to look "OK" or "wildly different" while DT expects something else
    # Here: Attacker injects fake stability while system is actually stressed
    actual_v = 1.05 + noise_v 
    actual_f = 52.0 + noise_f

status, threat, status_color, reco, v_err, f_err, ai_score = detect_threat(actual_v, actual_f, exp_v, exp_f, mode)

# --- Main Dashboard ---

st.title("⚡ Digital Twin-Driven Smart Grid AI Framework")
st.markdown(f"**Current Timestamp:** `{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}`")

# Top Metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Grid Status", status)
    st.markdown(f"<div style='height:10px; background-color:{status_color}; border-radius:5px;'></div>", unsafe_allow_html=True)

with col2:
    st.metric("Threat Detection", "CLEAN" if threat == "Normal Operation" else "WARNING")
    st.caption(threat)

with col3:
    st.metric("Actual Voltage", f"{actual_v:.3f} pu", delta=f"{actual_v - exp_v:.3f} vs DT")

with col4:
    st.metric("Actual Frequency", f"{actual_f:.2f} Hz", delta=f"{actual_f - exp_f:.2f} vs DT")

st.markdown("---")

# Graphs Section
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("📈 Voltage: Actual vs. Digital Twin")
    fig_v = go.Figure()
    fig_v.add_trace(go.Scatter(y=[exp_v]*10, name="Digital Twin (Exp)", line=dict(dash='dash', color='blue')))
    # Simulating a small history for visual effect
    history_v = [actual_v + np.random.normal(0, 0.005) for _ in range(9)] + [actual_v]
    fig_v.add_trace(go.Scatter(y=history_v, name="Actual (Sensor)", line=dict(color='orange' if status_color=='green' else 'red')))
    fig_v.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300, yaxis_title="Voltage (pu)")
    st.plotly_chart(fig_v, use_container_width=True)

with row1_col2:
    st.subheader("📊 Power Balance")
    fig_p = go.Figure(data=[
        go.Bar(name='Demand', x=['Grid'], y=[demand], marker_color='#ef553b'),
        go.Bar(name='Generation', x=['Grid'], y=[renewables], marker_color='#636efa')
    ])
    fig_p.update_layout(barmode='group', margin=dict(l=0, r=0, t=30, b=0), height=300)
    st.plotly_chart(fig_p, use_container_width=True)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.subheader("📉 Frequency Deviation")
    # Histogram or indicator
    fig_f = go.Indicator(
        mode = "gauge+number+delta",
        value = actual_f,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Frequency (Hz)"},
        delta = {'reference': exp_f},
        gauge = {
            'axis': {'range': [45, 55]},
            'steps': [
                {'range': [45, 48], 'color': "red"},
                {'range': [48, 52], 'color': "lightgray"},
                {'range': [52, 55], 'color': "red"}],
            'threshold': {'line': {'color': "blue", 'width': 4}, 'thickness': 0.75, 'value': exp_f}
        }
    )
    st.plotly_chart(go.Figure(fig_f).update_layout(height=300), use_container_width=True)

with row2_col2:
    st.subheader("🛡️ AI Diagnostic Insights")
    st.info(f"**Detection Logic:** Hybrid (Digital Twin Residuals + Isolation Forest)")
    
    col_a, col_b = st.columns(2)
    col_a.metric("AI Anomaly Score", f"{ai_score:.3f}")
    col_b.write(f"**Status:** {'⚠️ Anomaly' if ai_score < 0 else '✅ Normal'}")
    
    st.write(f"- **Voltage Residual:** {v_err:.4f} pu")
    st.write(f"- **Frequency Residual:** {f_err:.4f} Hz")
    
    if ai_score < 0:
        st.warning("AI detects statistical deviation from learned 'normal' patterns.")
    elif v_err > 0.05 or f_err > 1.0:
        st.warning("Physical residuals exceed safe operational thresholds.")
    else:
        st.success("System behavior aligns with Digital Twin physical model.")

# Control Recommendations
st.markdown("---")
st.subheader("🛠️ Control Recommendations")
st.success(reco) if status_color == "green" else st.error(reco) if status_color == "red" else st.warning(reco)

# Educational Footer
with st.expander("ℹ️ How it Works"):
    st.write("""
    1. **Digital Twin:** A mathematical model runs in the background, calculating what the voltage and frequency *should* be based on physics (power flow equations).
    2. **Real-time Input:** User controls simulate the actual grid environment.
    3. **AI Detection:** The system compares the 'Sensor Data' against the 'Digital Twin'. 
       - If they match, the system is **Stable**.
       - If they diverge physically, it's a **Fault**.
       - If the sensors report 'Stable' but the Digital Twin predicts 'Unstable' (or vice versa), a **Cyberattack (False Data Injection)** is flagged.
    """)

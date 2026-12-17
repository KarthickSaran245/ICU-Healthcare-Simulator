import time
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="ICU Healthcare Electronics Simulator", page_icon="🏥", layout="wide")
st.title("🏥 ICU Healthcare Electronics Simulator")
st.caption("Educational simulation only — all patient readings are synthetic.")

defaults = {
    "running": False, "history": [], "heart_rate": 82, "spo2": 98,
    "temperature": 37.0, "systolic": 120, "diastolic": 80,
    "patient_name": "Demo Patient", "patient_id": "SIM-001",
    "sim_start": None, "elapsed_before_pause": 0.0
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

st.sidebar.header("Patient & Simulation Controls")
st.session_state.patient_name = st.sidebar.text_input("Patient label", st.session_state.patient_name)
st.session_state.patient_id = st.sidebar.text_input("Simulation ID", st.session_state.patient_id)

st.sidebar.subheader("Virtual sensor inputs")
st.session_state.heart_rate = st.sidebar.slider("Heart rate (BPM)", 30, 180, int(st.session_state.heart_rate))
st.session_state.spo2 = st.sidebar.slider("SpO₂ (%)", 70, 100, int(st.session_state.spo2))
st.session_state.temperature = st.sidebar.slider("Temperature (°C)", 34.0, 42.0, float(st.session_state.temperature), 0.1)
st.session_state.systolic = st.sidebar.slider("Systolic BP (mmHg)", 60, 220, int(st.session_state.systolic))
st.session_state.diastolic = st.sidebar.slider("Diastolic BP (mmHg)", 30, 140, int(st.session_state.diastolic))

st.sidebar.subheader("Simulation")
start_col, stop_col = st.sidebar.columns(2)
if start_col.button("▶ Start", use_container_width=True):
    if not st.session_state.running:
        st.session_state.sim_start = time.time()
        st.session_state.running = True
if stop_col.button("⏹ Stop", use_container_width=True):
    if st.session_state.running:
        st.session_state.elapsed_before_pause += time.time() - st.session_state.sim_start
        st.session_state.sim_start = None
        st.session_state.running = False

if st.sidebar.button("＋ Record current reading", use_container_width=True):
    st.session_state.history.append({
        "Time": time.strftime("%H:%M:%S"),
        "Heart rate": st.session_state.heart_rate,
        "SpO2": st.session_state.spo2,
        "Temperature": st.session_state.temperature,
        "Systolic BP": st.session_state.systolic,
        "Diastolic BP": st.session_state.diastolic,
    })

left, right = st.columns([3, 1])
with left:
    st.subheader(f"Patient: {st.session_state.patient_name}")
    st.write(f"Simulation ID: **{st.session_state.patient_id}**")
with right:
    st.metric("Simulator status", "🟢 RUNNING" if st.session_state.running else "⏸ STOPPED")

hr, spo2 = st.session_state.heart_rate, st.session_state.spo2
temp = st.session_state.temperature
sys_bp, dia_bp = st.session_state.systolic, st.session_state.diastolic

alerts = []
if hr < 60 or hr > 100:
    alerts.append("Heart rate is outside the example reference range (60–100 BPM).")
if spo2 < 95:
    alerts.append("SpO₂ is below the example reference threshold (95%).")
if temp < 36.0 or temp > 37.5:
    alerts.append("Temperature is outside the example reference range (36.0–37.5 °C).")
if sys_bp < 90 or sys_bp > 140 or dia_bp < 60 or dia_bp > 90:
    alerts.append("Blood pressure is outside the example reference range.")

if alerts:
    st.error("⚠️ SIMULATED ALERT — " + " ".join(alerts))
else:
    st.success("🟢 No simulated threshold alerts for the current inputs.")

st.subheader("Patient vital-sign display")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("❤️ Heart rate", f"{hr} BPM")
m2.metric("🫁 SpO₂", f"{spo2}%")
m3.metric("🌡️ Temperature", f"{temp:.1f} °C")
m4.metric("🩺 Blood pressure", f"{sys_bp}/{dia_bp}", "mmHg")
m5.metric("🔊 Alarm", "ON" if alerts else "OFF")

st.subheader("ECG waveform — synthetic demonstration")

@st.fragment(run_every=1 if st.session_state.running else None)
def live_ecg():
    sample_rate, duration = 500, 5
    t = np.linspace(0, duration, sample_rate * duration, endpoint=False)
    elapsed = st.session_state.elapsed_before_pause
    if st.session_state.running and st.session_state.sim_start is not None:
        elapsed += time.time() - st.session_state.sim_start
    hr_now = max(int(st.session_state.heart_rate), 1)
    period = 60.0 / hr_now
    phase = np.mod(t + elapsed, period)

    def gaussian(x, mu, sigma):
        return np.exp(-0.5 * ((x - mu) / sigma) ** 2)

    ecg = (
        0.10 * gaussian(phase, 0.18 * period, 0.045 * period)
        - 0.15 * gaussian(phase, 0.38 * period, 0.012 * period)
        + 1.00 * gaussian(phase, 0.40 * period, 0.010 * period)
        - 0.25 * gaussian(phase, 0.43 * period, 0.016 * period)
        + 0.30 * gaussian(phase, 0.68 * period, 0.075 * period)
    )
    ecg += 0.015 * np.sin(2 * np.pi * 0.3 * (t + elapsed))
    fig, ax = plt.subplots(figsize=(12, 3))
    ax.plot(t, ecg, linewidth=1.2)
    ax.set_xlabel("Time window (seconds)")
    ax.set_ylabel("Synthetic amplitude (a.u.)")
    ax.set_title("LIVE ECG — RUNNING" if st.session_state.running else "ECG — PAUSED")
    ax.set_ylim(-0.35, 1.05)
    ax.grid(True, alpha=0.3)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

live_ecg()

st.subheader("Virtual electronics status")
e1, e2, e3 = st.columns(3)
e1.metric("Virtual controller", "ESP32 (simulated)")
e2.metric("Warning LED", "ON" if alerts else "OFF")
e3.metric("Buzzer", "ON" if alerts else "OFF")
st.caption("The controller, LED and buzzer are software representations; no physical hardware is connected.")

st.subheader("Patient reading log")
if st.session_state.history:
    df = pd.DataFrame(st.session_state.history)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("⬇ Download readings as CSV", df.to_csv(index=False).encode("utf-8"),
                       file_name="icu_simulated_readings.csv", mime="text/csv")
else:
    st.info("No readings recorded yet. Use 'Record current reading' in the sidebar.")

st.divider()
st.caption("SAFETY: This is a classroom software prototype using generated values, not a medical device. "
           "Thresholds are simplified examples and must not guide diagnosis, treatment, or real patient-care decisions.")
st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; padding:20px;">
        <h3>Developed By</h3>
        <h2 style="color:#3498db;">
            KARTHICKSARAN S
        </h2>
        <p>Electronics and Communication Engineering</p>
        <p>ICU Healthcare Monitoring System | 2026</p>
    </div>
    """,
    unsafe_allow_html=True
)
streamlit
numpy
pandas
matplotlib
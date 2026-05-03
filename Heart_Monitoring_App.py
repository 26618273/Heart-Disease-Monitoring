import streamlit as st
import pandas as pd
import numpy as np
import random
import matplotlib.pyplot as plt

st.set_page_config(page_title="Remote Heart Monitoring System", layout="wide")


#Accessibility controls


st.sidebar.markdown("## Accessibility Settings")

high_contrast = st.sidebar.toggle("High Contrast Mode")
large_text = st.sidebar.toggle("Large Text Mode")

if high_contrast:
    st.markdown("""
        <style>
        .stApp { background-color: #000000 !important; color: #FFFFFF !important; }
        section[data-testid="stSidebar"] { background-color: #000000 !important; }
        div[data-testid="metric-container"] {
            background-color: #111111 !important;
            border: 2px solid #FFFFFF !important;
            padding: 12px;
            border-radius: 10px;
        }
        h1, h2, h3, h4, h5, h6, p, span, label {
            color: #FFFFFF !important;
        }
        </style>
    """, unsafe_allow_html=True)

if large_text:
    st.markdown("""
        <style>
        html, body, [class*="css"] { font-size: 20px !important; }
        </style>
    """, unsafe_allow_html=True)


#Header


st.title("Remote Heart Monitoring Prototype")
st.markdown("Heart Disease Monitoring via Simulated IoT Telemetry")
st.markdown("---")


#Load data


@st.cache_data
def load_data():
    return pd.read_csv("heart.csv")

data = load_data()


#Mode selection


mode = st.sidebar.selectbox(
    "Select Interface Mode",
    ["Patient View", "Specialist Dashboard"]
)


#Helper functions


def format_gender(value):
    return "M" if value == 1 else "F"

def format_angina(value):
    return "Yes" if value == 1 else "No"

def simulate_live_metrics(patient):
    return {
        "heart_rate": random.randint(60, 130),
        "systolic_bp": random.randint(100, 170),
        "cholesterol": random.randint(150, 300),
    }

def calculate_risk(metrics):
    score = 0
    alerts = []

    if metrics["heart_rate"] > 100:
        score += 2
        alerts.append("Elevated Heart Rate")

    if metrics["systolic_bp"] > 140:
        score += 2
        alerts.append("Hypertension Risk")

    if metrics["cholesterol"] > 240:
        score += 1
        alerts.append("High Cholesterol")

    if score >= 4:
        status = "CRITICAL"
    elif score == 3:
        status = "HIGH"
    elif score == 2:
        status = "MODERATE"
    else:
        status = "STABLE"

    return status, score, alerts


#Patient view


if mode == "Patient View":

    patient_id = st.selectbox("Select Patient Record", data.index)
    patient = data.loc[patient_id]

    #Initialize session state
    if "current_patient" not in st.session_state:
        st.session_state.current_patient = patient_id
        st.session_state.live_metrics = simulate_live_metrics(patient)

    #If new patient selected >>> regenerate once
    if patient_id != st.session_state.current_patient:
        st.session_state.current_patient = patient_id
        st.session_state.live_metrics = simulate_live_metrics(patient)

    #Manual refresh button
    if st.button("Refresh Live Metrics"):
        st.session_state.live_metrics = simulate_live_metrics(patient)

    metrics = st.session_state.live_metrics
    status, score, alerts = calculate_risk(metrics)

    #Live telemetry
    st.subheader("Live Telemetry")
    col1, col2, col3 = st.columns(3)
    col1.metric("Live Heart Rate (bpm)", metrics["heart_rate"])
    col2.metric("Systolic Blood Pressure (mmHg)", metrics["systolic_bp"])
    col3.metric("Live Cholesterol (mg/dL)", metrics["cholesterol"])

    st.markdown("---")

    #Clinical profile
    st.subheader("Patient Clinical Profile")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Age", patient["age"])
    c2.metric("Gender", format_gender(patient["sex"]))
    c3.metric("Chest Pain Type", patient["cp"])
    c4.metric("Resting BP (mmHg)", patient["trestbps"])

    c5, c6, c7 = st.columns(3)
    c5.metric("Serum Cholesterol", patient["chol"])
    c6.metric("Max Heart Rate Achieved", patient["thalach"])
    c7.metric("Exercise Induced Angina", format_angina(patient["exang"]))

    st.metric("ST Depression (oldpeak)", patient["oldpeak"])

    st.markdown("---")

    #Risk assessment
    st.subheader("Risk Assessment")

    if status == "CRITICAL":
        st.error(status)
    elif status == "HIGH":
        st.warning(status)
    elif status == "MODERATE":
        st.info(status)
    else:
        st.success(status)

    st.write(f"Risk Score: {score}")

    if alerts:
        st.markdown("### Clinical Alerts")
        for alert in alerts:
            st.write(f"- {alert}")
    else:
        st.write("All monitored metrics within acceptable range.")

    #Escalation section
    if status in ["HIGH", "CRITICAL"]:

        st.markdown("---")
        st.subheader("Next Steps & Escalation")

        st.warning("Immediate clinical review recommended.")

        st.markdown("**Please Contact:**")
        st.write("Primary Cardiologist: Dr. [Name Placeholder]")
        st.write("Emergency Contact Number: +44 0000 000000")

        st.markdown("**Nearest Hospital:**")
        st.write("St. Example Heart Institute")
        st.write("123 Medical Avenue")
        st.write("Estimated Distance: 2.4 km")

    st.markdown("---")

    #Trend chart
    st.subheader("Simulated 30-Minute Trend")

    trend_data = pd.DataFrame({
        "Heart Rate": np.random.normal(metrics["heart_rate"], 5, 30),
        "Systolic BP": np.random.normal(metrics["systolic_bp"], 5, 30)
    })

    st.line_chart(trend_data)


#Specialist dashboard


else:

    st.subheader("Patient Risk Overview")

    overview = []

    for i in data.index[:50]:
        patient = data.loc[i]
        metrics = simulate_live_metrics(patient)
        status, score, alerts = calculate_risk(metrics)

        overview.append({
            "Patient ID": i,
            "Age": patient["age"],
            "Gender": format_gender(patient["sex"]),
            "Risk Score": score,
            "Status": status
        })

    overview_df = pd.DataFrame(overview)

    st.dataframe(
        overview_df.sort_values(by="Risk Score", ascending=False),
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Risk Distribution Overview")

    risk_counts = overview_df["Status"].value_counts()

    fig, ax = plt.subplots(figsize=(3.5, 3.5))

    colors = ["#00FF00", "#FFFF00", "#FFA500", "#FF0000"]

    ax.pie(
        risk_counts,
        labels=risk_counts.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=colors
    )

    ax.axis("equal")

    if high_contrast:
        fig.patch.set_facecolor("black")
        ax.set_title("Patient Risk Distribution", color="white")
    else:
        ax.set_title("Patient Risk Distribution")

    st.pyplot(fig)


#Security panel


st.sidebar.markdown("---")
st.sidebar.markdown("### Security & Privacy")
st.sidebar.write("""
- Dataset is anonymised
- No external transmission
- Transparent rule-based logic
- GDPR-aligned design
""")

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="AI-Based Network Intrusion Detection", layout="wide")

st.title("AI-Based Network Intrusion Detection System (NIDS)")
st.write("Prototype system for anomaly detection using Machine Learning.")

model = None

def load_simulated_data(n_samples=500):
    np.random.seed(42)

    data = {
        "packet_size": np.random.randint(40, 1500, n_samples),
        "duration": np.random.uniform(0.01, 10.0, n_samples),
        "src_bytes": np.random.randint(0, 5000, n_samples),
        "dst_bytes": np.random.randint(0, 5000, n_samples),
        "failed_logins": np.random.randint(0, 5, n_samples),
    }

    df = pd.DataFrame(data)

    # Simple attack rule for labels (demo only)
    df["label"] = np.where(
        (df["packet_size"] > 1200) |
        (df["failed_logins"] > 2) |
        (df["dst_bytes"] > 4000),
        1,  # attack
        0   # normal
    )
    return df
def train_model(df):
    global model
    features = df.drop("label", axis=1)
    labels = df["label"]
    model = RandomForestClassifier(n_estimators=120, random_state=42)
    model.fit(features, labels)

    return model
def predict_packet(input_data):
    if model is None:
        return "Model not trained yet"

    features = pd.DataFrame([input_data])
    prediction = model.predict(features)[0]

    return "Attack" if prediction == 1 else "Normal"

# -----------------------------
# Sidebar — Train Model
# -----------------------------
st.sidebar.header("Model Controls")

if st.sidebar.button("Train Model Now"):
    st.sidebar.write("Training model... please wait")

    df = load_simulated_data()
    model = train_model(df)

    st.sidebar.success("Model trained successfully!")
    st.sidebar.write(f"Training samples: {len(df)}")

    st.subheader("Traffic Distribution (Simulation Data)")
    fig, ax = plt.subplots()
    df["label"].value_counts().plot(kind="bar", ax=ax)
    st.pyplot(fig)

# -----------------------------
# Live Traffic Simulator
# -----------------------------
st.header("Live Traffic Simulator")

col1, col2, col3 = st.columns(3)

with col1:
    packet_size = st.number_input("Packet Size (bytes)", 40, 2000, 500)

with col2:
    duration = st.number_input("Connection Duration (sec)", 0.01, 20.0, 2.5)

with col3:
    failed_logins = st.number_input("Failed Logins", 0, 10, 0)

src_bytes = st.slider("Source Bytes", 0, 5000, 1200)
dst_bytes = st.slider("Destination Bytes", 0, 5000, 800)

if st.button("Analyze Traffic"):
    input_data = {
        "packet_size": packet_size,
        "duration": duration,
        "src_bytes": src_bytes,
        "dst_bytes": dst_bytes,
        "failed_logins": failed_logins
    }

    result = predict_packet(input_data)

    st.subheader("Result")
    if result == "Attack":
        st.error("⚠ Intrusion Detected — Potential Attack Traffic")
    else:
        st.success("✓ Traffic Appears Normal")

<div align="center">
  <img src="assets/banner.png" alt="EdgeGuard AI Project Banner" width="100%" />
</div>

# EdgeGuard AI — 3D Industrial Digital Twin & Edge Predictive Maintenance

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-RandomForest-F7931E?style=flat&logo=scikit-learn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-WebGL-000000?style=flat&logo=three.js&logoColor=white)
![Azure ML](https://img.shields.io/badge/Azure%20ML-SDK%20v2-0078D4?style=flat&logo=microsoft-azure&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-10B981?style=flat)

**EdgeGuard AI** is an industrial predictive maintenance and 3D digital twin platform that pairs local on-premises Random Forest edge inference with an interactive Three.js WebGL factory floor and optional Microsoft Azure Machine Learning Model Registry integration.

---

## Problem Statement

Unplanned downtime across manufacturing lines leads to costly emergency repairs and production halts. Cloud-only condition monitoring introduces network latency and fails when plant-floor connectivity drops. Operators need a system that evaluates machine health locally with deterministic safety fallbacks while presenting fleet condition intuitively in real time.

## Proposed Solution

EdgeGuard AI decouples model governance from local runtime execution:
- **Local Edge Inference:** A serialized `RandomForestClassifier` evaluates six-feature telemetry snapshots locally via a NumPy single-sample fast-path (`n_jobs=1`), eliminating cloud roundtrips and multi-core threadpool overhead.
- **Dual-Layer Health Resolver:** Combines calibrated ML failure probabilities (configurable cutoff) with deterministic engineering safety limits (temperature, torque, tool wear, rotational speed).
- **Interactive 3D Digital Twin:** Visualizes six industrial assets with live status beacons, fault-injection controls, SCADA telemetry trends, and CSV export.

---

## Key Features

- **Interactive 3D Factory Floor (`src/digital_twin_3d.py`):** Six distinct Three.js WebGL assets (`M-01` CNC Machine, `M-02` Industrial Motor, `M-03` Hydraulic Press, `M-04` Conveyor System, `M-05` Cooling Unit, `M-06` Assembly Station) plus an autonomous inspection AGV and an automatic Canvas 2D fallback.
- **Dual-Layer Predictive Maintenance (`src/inference.py`):** Evaluates calibrated failure probability alongside hard physical safety thresholds (`Process Temp > 46.5°C`, `Torque > 68.0 Nm`, `Tool Wear > 200 min`, `Speed < 1300 or > 2150 RPM`).
- **On-Demand Fault Injection (`src/fleet_manager.py`):** Simulate four physical failure profiles (*Mechanical Overstrain*, *Thermal Surge*, *Tool Wear Critical*, *Vibration & Bearing Fault*) and inspect live cascade alerts.
- **Configurable Risk Cutoff & Live Latency Telemetry (`app.py`):** Tune the failure-risk probability threshold dynamically from the sidebar and monitor real measured per-machine inference latency in the SCADA header.
- **Azure ML SDK v2 Staging (`src/azure_integration.py`):** Registers `models/machine_health_model.joblib` to Azure ML Model Registry when credentials are configured, with zero-crash fallback to autonomous local simulation mode.

---

## System Architecture

<div align="center">
  <img src="assets/architecture.png" alt="EdgeGuard AI System Architecture" width="100%" />
</div>

### Component Data Flow

```mermaid
flowchart TD
    S["Simulated IoT Sensors<br/>(6 Machines: Temp, RPM, Torque, Wear, Load)"] -->|"Telemetry Dict"| I["EdgeInferenceEngine<br/>(NumPy Fast-Path + RandomForest)"]
    AZ["Azure ML Registry v2<br/>(Optional Model Sync)"] -.->|"Model Artifact (.joblib)"| I
    I -->|"Risk Score + Latency"| R["Dual-Layer Safety Resolver<br/>(Probabilistic Cutoff + Physics Limits)"]
    R -->|"Normal / Warning / Critical"| UI["Streamlit SCADA + Three.js 3D Twin<br/>(Live Trends, Fault Controls, CSV Export)"]
```

---

## Working Methodology & Algorithms

1. **Synthetic Physics-Correlated Dataset (`generate_dataset.py`):** Generates 2,500 records modeling thermal rise from ambient air temperature and load, inverse speed-torque correlation, and three failure modes (Tool Wear Failure, Heat Dissipation Failure, Overstrain Failure) with 3% boundary label noise.
2. **Model Training & Stratified Evaluation (`train_model.py`):** Trains a balanced `RandomForestClassifier` (`n_estimators=120`, `max_depth=12`, `class_weight="balanced_subsample"`) on an 80/20 stratified split (2,000 train / 500 held-out test) and writes `models/machine_health_model.joblib` and `models/model_metrics.json`.
3. **Explainable Feature Influence (`src/inference.py`):** Weights standardized z-score deviations against model feature importances to highlight which physical sensors drive each risk score.

---

## Verified Model Benchmarks & Performance

Measured on the **500-sample held-out test set** (`models/model_metrics.json`):

| Metric | Measured Value |
| :--- | :---: |
| **Accuracy** | **87.60%** |
| **Precision** | **75.24%** |
| **Recall** | **68.70%** |
| **F1-Score** | **0.7182** |
| **ROC-AUC** | **0.8913** |

- **Confusion Matrix (500 test samples):** `TN = 359`, `FP = 26`, `FN = 36`, `TP = 79`.
- **Top Feature Importances:** Process Temperature (`28.58%`), Tool Wear (`25.67%`), Torque (`13.91%`), Air Temperature (`13.48%`), Rotational Speed (`9.57%`), Machine Load (`8.79%`).
- **Single-Sample Inference Optimization:** Switching `RandomForestClassifier` inference from `n_jobs=-1` (DataFrame input) to `n_jobs=1` (NumPy array fast-path) reduced measured CPU prediction latency from **~72.9 ms** to **~11–23 ms** per snapshot.
- **Benchmark Hardware & Environment:** Windows 11 (AMD64), 8-core / 16-thread `AuthenticAMD` CPU, 15.4 GB RAM, Python 3.12.10, `scikit-learn 1.9.1`, `pandas 3.1.1`, `streamlit 1.67.0`.

---

## Application Screenshots & Demonstration

### Nominal Fleet Overview
![EdgeGuard AI Nominal Dashboard](assets/dashboard_overview.png)

### Live Fault Injection (Critical Alert State)
![EdgeGuard AI Critical Fault Injection](assets/fault_injection_critical.png)

### Fault Detection Transition Demo
![EdgeGuard AI Fault Detection Demo](assets/demo_fault_detection.gif)

---

## Project Structure

```text
EdgeGuard-AI/
├── app.py                          # Main Streamlit SCADA & 3D Digital Twin dashboard
├── generate_dataset.py             # Physics-inspired industrial sensor dataset synthesizer
├── train_model.py                  # Stratified Random Forest training & evaluation script
├── azure_ml_register.py            # Azure ML SDK v2 model registration CLI utility
├── requirements.txt                # Python dependencies
├── .env.example                    # Optional Azure ML & simulation configuration template
├── .github/workflows/ci.yml        # Automated Python 3.11/3.12 unit test CI
├── LICENSE                         # MIT License
├── src/
│   ├── __init__.py
│   ├── inference.py                # Low-latency edge inference & safety threshold resolver
│   ├── fleet_manager.py            # 6-machine telemetry & fault-injection state manager
│   ├── digital_twin_3d.py          # Three.js WebGL scene + Canvas 2D fallback generator
│   ├── simulator.py                # Standalone single-machine telemetry stream simulator
│   └── azure_integration.py        # Azure ML workspace connector with local fallback
├── models/
│   ├── machine_health_model.joblib # Serialized Random Forest model artifact
│   └── model_metrics.json          # Held-out test evaluation metrics
├── data/
│   └── machine_sensor_data.csv     # 2,500-row synthetic sensor dataset
├── deployment/
│   ├── Dockerfile.amd64            # Container specification for IoT Edge deployment
│   ├── deployment.template.json    # Azure IoT Edge deployment manifest template
│   ├── module.json                 # Module metadata
│   └── architecture.md             # Deployment topology notes
├── assets/                         # Project banner, architecture diagram, and screenshots
└── tests/
    └── test_edgeguard.py           # Unit & integration test suite
```

---

## Installation & Usage

### Prerequisites
- Python 3.11+

### Setup
```bash
git clone https://github.com/shrushti96-dot/EdgeGuard-AI.git
cd EdgeGuard-AI
pip install -r requirements.txt
```

### Run Tests
```bash
python -m unittest discover -s tests -v
```

### Launch the Dashboard
```bash
python -m streamlit run app.py
```
Open `http://localhost:8501` in your browser.

### Optional: Regenerate Dataset or Retrain Model
```bash
python generate_dataset.py
python train_model.py
```

### Optional: Azure ML Registration
Copy `.env.example` to `.env`, populate `AZURE_SUBSCRIPTION_ID`, `AZURE_RESOURCE_GROUP`, and `AZURE_WORKSPACE_NAME`, authenticate with `az login`, and run:
```bash
python azure_ml_register.py
```

---

## Limitations & Future Enhancements

- **Simulated Telemetry:** Sensor streams and fault modes are generated by software physics models rather than live OPC-UA/MQTT PLC hardware.
- **Synthetic Training Split:** Model metrics reflect the 2,500-row synthetic dataset and should be recalibrated before industrial deployment.
- **Future Work:** Connect live MQTT/Azure IoT Hub telemetry ingestion, add streaming drift detection, and integrate automated maintenance ticketing webhooks.

---

## Contributor & License

- **Author:** Shrushti Shinde ([`shrushti96-dot`](https://github.com/shrushti96-dot))
- **License:** [MIT License](LICENSE)

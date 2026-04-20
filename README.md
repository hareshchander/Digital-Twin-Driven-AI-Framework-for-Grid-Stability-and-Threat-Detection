# ⚡ Digital Twin-Driven AI Framework for Grid Stability & Threat Detection

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.20+-FF4B4B.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An interactive simulation-based smart grid platform where a Digital Twin monitors expected behavior and an AI model identifies instabilities, faults, and cyber-attacks.

---

## 🎯 Project Objective
This project demonstrates how digital twins and AI can improve grid security in renewable-rich power systems. By comparing real-time sensor data against a physics-informed digital reference, the system can distinguish between physical load spikes and malicious data manipulation.

## 🛠️ Key Features
- **Digital Twin Modeling:** A rule-based model predicting ideal voltage and frequency based on demand/generation.
- **Hybrid AI Detection:** Integrated **Isolation Forest** (Unsupervised ML) and physics-informed residual analysis.
- **Threat Scenarios:**
  - **Normal Operation:** Stable grid with minor fluctuations.
  - **Fault Detection:** Immediate identification of physical disturbances (e.g., load spikes).
  - **Cyberattack Detection:** Identifies False Data Injection (FDI) attacks by spotting divergences from the Digital Twin.
- **Real-time Dashboard:** Interactive charts, status gauges, and automated control recommendations.
- **Data Analytics:** Export simulated time-series data as CSV for further research.

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.8 or higher
- Git

### 2. Installation
Clone the repository:
```bash
git clone https://github.com/yourusername/digital-twin-grid-ai.git
cd digital-twin-grid-ai
```

Install the required dependencies:
```bash
pip install -r requirements.txt
```

### 3. Run the App
```bash
streamlit run app.py
```

## 🧠 Methodology
1. **The Digital Twin:** Acts as the "ideal" system state. It uses simplified power flow logic to calculate what the voltage and frequency *should* be given the current demand and renewable generation levels.
2. **The AI Engine:** Compares the sensor residuals ($Actual - Expected$).
   - Large residuals in both $V$ and $f$ usually indicate a **Fault**.
   - Large residuals while the user-controlled inputs imply stability indicate a **Cyberattack**.
   - The **Isolation Forest** model assigns an anomaly score based on these deviations.

## 📦 Project Structure
- `app.py`: Main Streamlit application and logic.
- `requirements.txt`: Python package dependencies.
- `.gitignore`: Files and folders to exclude from version control.
- `README.md`: This documentation.

## 📜 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
*Created for academic research and professional demonstration in the field of Smart Grid Security and AI/ML.*

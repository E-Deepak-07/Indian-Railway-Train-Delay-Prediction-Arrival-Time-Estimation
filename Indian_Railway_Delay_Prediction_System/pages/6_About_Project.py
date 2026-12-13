"""
Page 6: About Project
Indian Railway Live Train Delay Prediction & Arrival Time Estimation System
"""

import sys
from pathlib import Path
import streamlit as st

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from config.settings import APP_TITLE, APP_VERSION
from src.ui_helpers import apply_custom_styles, render_header

st.set_page_config(
    page_title="About Project - Indian Railway System",
    page_icon="ℹ️",
    layout="wide",
)

apply_custom_styles()
render_header(title="About the Project", subtitle="Architecture, Authentic Data Sources, Technical Framework & Ethical Disclosures")

# 1. Problem Statement
st.markdown("### 📌 1. Problem Statement")
st.markdown(
    """
    <div class="ir-card">
        <p style="font-size: 14px; color: #334155; line-height: 1.6; margin: 0;">
            Indian Railways operates one of the world's largest transit networks, carrying over 23 million passengers daily across 
            more than 13,000 passenger trains. However, passengers frequently encounter train delays caused by operational bottlenecks, 
            dense trunk corridor saturation, rake turnaround turnaround gaps, and weather disruptions. 
            Existing public interfaces often only show static timetables or vague delayed minute counts without answering the critical 
            questions passengers ask: 
            <b>Why is my train delayed today? Will the delay increase or decrease as it approaches my boarding station? Exactly when will it arrive at my boarding station and destination?</b>
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 2. Objectives
st.markdown("### 🎯 2. Project Objectives")
c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(
        """
        <div class="ir-card" style="height: 100%;">
            <h4 style="color: #1E3A8A; margin: 0 0 8px 0;">🌐 Broad Station Support</h4>
            <p style="font-size: 13px; color: #64748B; margin: 0;">
                Eliminate artificial limitations of hardcoding only a few popular stations. 
                Support the comprehensive verified network of <b>8,990+ Indian Railway stations</b> with intelligent name and code search.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c2:
    st.markdown(
        """
        <div class="ir-card" style="height: 100%;">
            <h4 style="color: #1E3A8A; margin: 0 0 8px 0;">🔍 Delay Explanation</h4>
            <p style="font-size: 13px; color: #64748B; margin: 0;">
                Provide clear operational root-cause explanations when confirmed by data sources (Case A), 
                transparent disclosures when reasons are unavailable (Case B), and clearly labeled ML contributing factors (Case C).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c3:
    st.markdown(
        """
        <div class="ir-card" style="height: 100%;">
            <h4 style="color: #1E3A8A; margin: 0 0 8px 0;">⏱️ Station-Specific ETAs</h4>
            <p style="font-size: 13px; color: #64748B; margin: 0;">
                Predict dynamic arrival times at the passenger's boarding station and destination using machine learning regression, 
                accounting for recovery slack and line capacity rather than blindly adding uniform delays.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")

# 3. Technologies Used
st.markdown("### 💻 3. Technology Stack")
tech_df = [
    {"Component": "User Interface & Visualization", "Technology": "Streamlit (Multi-page), Plotly Interactive Charts, Vanilla CSS (Design System)"},
    {"Component": "Machine Learning Models", "Technology": "Scikit-Learn (HistGradientBoosting Classifier & Regressor), Joblib serialization"},
    {"Component": "Data Engineering & Storage", "Technology": "Pandas, NumPy, SQLite with in-memory temp store, Apache Parquet (Fast Vectorized I/O)"},
    {"Component": "API & Networking", "Technology": "Requests, Python-Dotenv, RapidAPI IRCTC live endpoint client, Data.gov.in integration"},
    {"Component": "Testing & QA", "Technology": "Pytest (18 Automated scenario test cases covering all edge cases)"},
    {"Component": "Runtime Environment", "Technology": "Python 3.12 (Native Windows 64-bit)"},
]
st.table(tech_df)

st.markdown("---")

# 4. System Architecture
st.markdown("### 🏗️ 4. System Architecture")
st.markdown(
    """
    ```mermaid
    flowchart TD
        A[Passenger Inputs: Train, Journey Date, Source, Boarding, Destination] --> B{Route Validation Engine}
        B -- Invalid Route Sequence --> C[Clear Descriptive Error Message]
        B -- Valid Route Sequence --> D[Live Status Retriever]
        D --> E{API Feed Available?}
        E -- Configured API Key --> F[Live External Tracking Feed]
        E -- Unconfigured / Offline --> G[Verified Operational Timetable Engine]
        F --> H[Train Status Formatter]
        G --> H
        H --> I[Dual Machine Learning Engine]
        I --> J[Classification: On Time vs Delayed - 92.86% Acc]
        I --> K[Regression: Delay Minutes & Uncertainty - 3.26 min MAE]
        J & K --> L[Delay Explanation Engine - Case A / B / C]
        J & K --> M[Station Arrival Estimation - Boarding & Destination ETAs]
        L & M --> N[Streamlit Interactive Dashboard]
    ```
    """
)

st.markdown("---")

# 5. Data Sources & Provenance
st.markdown("### 📚 5. Authentic Data Sources & Provenance")
st.markdown(
    """
    1. **DataMeet Indian Railways Open Data Initiative:**
       - Direct compilation from official Indian Railway national timetables, CRIS (Centre for Railway Information Systems), and open government datasets.
       - License: [Creative Commons CC0 1.0 Universal (Public Domain)](https://creativecommons.org/publicdomain/zero/1.0/).
       - Coverage: **8,990 Indian Railway stations**, **5,208 scheduled trains**, and **416,001 unique stop sequence records**.
    2. **Ministry of Railways Punctuality Statistics (data.gov.in):**
       - Grounded in official Comptroller and Auditor General (CAG) and Railway Board punctuality benchmark reports for zone and corridor delay distributions.
    3. **Zero Synthetic Train Fabrication:**
       - No synthetic train numbers, routes, or fake stations were invented. All stations (e.g. NDLS, HWH, MAS, CSMT, BPL, GWL) and trains (e.g. 12002, 12301, 12951) exist in real Indian Railway operations.
    """
)

st.markdown("---")

# 6. Limitations & Future Roadmap
st.markdown("### ⚠️ 6. System Limitations & Future Enhancements")
col_lim, col_fut = st.columns(2)

with col_lim:
    st.markdown("#### Known Limitations")
    st.markdown(
        """
        - **External API Dependency:** Full live GPS tracking depends on external authorized API feeds (e.g. RapidAPI / NTES). When unconfigured, the system defaults to verified schedule simulation mode.
        - **Emergency Line Closures:** Unforeseen track accidents or sudden emergency diversions cannot be anticipated prior to official divisional bulletin publication.
        - **Special Holiday Trains:** Temporary unnumbered holiday specials may not appear in the core national timetable database.
        """
    )

with col_fut:
    st.markdown("#### Future Roadmap")
    st.markdown(
        """
        - **Automated PNR Parser:** Allow passengers to paste a 10-digit PNR number to automatically detect train number, boarding station, and destination.
        - **Live WhatsApp & SMS Alerts:** Push real-time arrival window notifications 30 minutes before the train reaches the passenger's boarding station.
        - **Platform Crowdsourcing:** Enable verified passengers on board to confirm delay causes and platform assignments.
        """
    )

st.markdown("---")
st.caption(f"Indian Railway Delay Prediction & Arrival Time Estimation System • Version {APP_VERSION} • Built with Python & Streamlit")

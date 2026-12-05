import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import gspread
from google.oauth2.service_account import Credentials

# পেজ কনফিগারেশন
st.set_page_config(
    page_title="ফ্রেশ সেলস ও টার্গেট ট্র্যাকার",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- মোবাইল-রেসপন্সিভ ও আধুনিক লুকের জন্য Custom CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Hind Siliguri', sans-serif;
    }

    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
        padding-left: 1rem;
        padding-right: 1rem;
        max-width: 1200px;
    }

    .hero-banner {
        background: linear-gradient(135deg, #0f4c81 0%, #1d70b8 60%, #00a896 100%);
        color: #ffffff;
        padding: 18px 20px;
        border-radius: 16px;
        margin-bottom: 16px;
        box-shadow: 0 6px 18px rgba(15, 76, 129, 0.18);
    }
    .hero-title {
        font-size: 1.35rem;
        font-weight: 700;
        margin: 0 0 4px 0;
        line-height: 1.3;
    }
    .hero-sub {
        font-size: 0.92rem;
        opacity: 0.92;
        margin: 0;
    }

    .kpi-card {
        background: #ffffff;
        border: 1px solid #e6ecf2;
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.04);
        margin-bottom: 10px;
        border-left: 5px solid #1d70b8;
    }
    .kpi-card.green { border-left-color: #0e9f6e; }
    .kpi-card.amber { border-left-color: #d97706; }
    .kpi-card.red { border-left-color: #dc2626; }

    .kpi-label {
        font-size: 0.82rem;
        color: #5a6877;
        font-weight: 600;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 1.25rem;
        font-weight: 700;
        color: #102a43;
        margin-bottom: 2px;
    }
    .kpi-note {
        font-size: 0.78rem;
        color: #486581;
    }

    .sr-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 15px 16px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
    }
    .sr-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        padding-bottom: 8px;
        border-bottom: 1px dashed #cbd5e1;
    }
    .sr-name {
        font-size: 1.08rem;
        font-weight: 700;
        color: #0f172a;
    }
    .sr-badge {
        background: #e0f2fe;
        color: #0369a1;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 999px;
    }
    .sr-badge.good {
        background: #dcfce7;
        color: #15803d;
    }
    .sr-badge.warn {
        background: #fef3c7;
        color: #b45309;
    }

    .sr-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 8px;
        margin-bottom: 10px;
    }
    .sr-metric-box {
        background: #f8fafc;
        border-radius: 10px;
        padding: 8px 10px;
    }
    .sr-metric-title {
        font-size: 0.74rem;
        color: #64748b;
    }
    .sr-metric-num {
        font-size: 0.98rem;
        font-weight: 700;
        color: #1e293b;
    }
    .shortfall-text {
        color: #dc2626 !important;
    }
    .sales-text {
        color: #059669 !important;
    }

    .progress-wrap {
        background: #e2e8f0;
        border-radius: 999px;
        height: 9px;
        overflow: hidden;
        margin-top: 6px;
    }
    .progress-fill {
        height: 100%;
        background: linear-gradient(90deg, #1d70b8, #00a896);
        border-radius: 999px;
    }

    .stButton > button {
        width: 100%;
        border-radius: 10px !important;
        padding: 0.55rem 1rem !important;
        font-weight: 600 !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        overflow-x: auto;
        flex-wrap: nowrap;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px 10px 0 0;
        padding: 8px 12px;
        font-weight: 600;
        white-space: nowrap;
    }
</style>
""", unsafe_allow_html=True)

LOCAL_BACKUP_FILE = "sales_data.json"

DEFAULT_DATA = {
    "rates": {"pen": 5.0, "stationery": 4.0, "khata": 200000.0},
    "srs": ["আল-আমিন", "নাজমুল", "তাইজুল", "কামরুল", "মোয়াজ্জেম", "মামুন"],
    "monthly_targets": {
        "আল-আমিন": {"pen": 20000, "stationery": 15000, "khata": 2.5},
        "নাজমুল": {"pen": 18000, "stationery": 12000, "khata": 2.0},
        "তাইজুল": {"pen": 22000, "station

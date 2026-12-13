"""
UI Helpers and Modern Styling Components
Indian Railway Train Delay Prediction & Arrival Time Estimation System
"""

import streamlit as st
from config.settings import APP_SUBTITLE, APP_TITLE, APP_VERSION


def apply_custom_styles():
    """Inject modern CSS for sleek aesthetics, glassmorphism, and responsive layout."""
    st.markdown(
        """
        <style>
        /* Google Fonts Import */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* Top Header Styling */
        .ir-header-container {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 50%, #0369A1 100%);
            border-radius: 16px;
            padding: 24px 32px;
            color: #FFFFFF;
            margin-bottom: 24px;
            box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.25);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }

        .ir-header-title {
            font-size: 26px;
            font-weight: 800;
            letter-spacing: -0.5px;
            margin: 0;
            color: #FFFFFF;
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .ir-header-subtitle {
            font-size: 14px;
            font-weight: 400;
            color: #94A3B8;
            margin-top: 6px;
            margin-bottom: 0;
        }

        .ir-badge {
            background: rgba(255, 255, 255, 0.15);
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.5px;
            text-transform: uppercase;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        /* Card Container */
        .ir-card {
            background: #FFFFFF;
            border-radius: 14px;
            padding: 22px;
            border: 1px solid #E2E8F0;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05);
            margin-bottom: 20px;
        }

        /* Status Banner */
        .status-banner-scheduled {
            background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
            color: #FFFFFF;
            border-radius: 14px;
            padding: 22px 28px;
            margin-bottom: 20px;
            box-shadow: 0 8px 20px -4px rgba(37, 99, 235, 0.35);
        }

        .status-banner-on-time {
            background: linear-gradient(135deg, #064E3B 0%, #059669 100%);
            color: #FFFFFF;
            border-radius: 14px;
            padding: 22px 28px;
            margin-bottom: 20px;
            box-shadow: 0 8px 20px -4px rgba(5, 150, 105, 0.35);
        }

        .status-banner-delayed {
            background: linear-gradient(135deg, #7F1D1D 0%, #DC2626 100%);
            color: #FFFFFF;
            border-radius: 14px;
            padding: 22px 28px;
            margin-bottom: 20px;
            box-shadow: 0 8px 20px -4px rgba(220, 38, 38, 0.35);
        }

        .status-banner-departed {
            background: linear-gradient(135deg, #92400E 0%, #D97706 100%);
            color: #FFFFFF;
            border-radius: 14px;
            padding: 22px 28px;
            margin-bottom: 20px;
            box-shadow: 0 8px 20px -4px rgba(217, 119, 6, 0.35);
        }

        .status-banner-early {
            background: linear-gradient(135deg, #0369A1 0%, #0EA5E9 100%);
            color: #FFFFFF;
            border-radius: 14px;
            padding: 22px 28px;
            margin-bottom: 20px;
            box-shadow: 0 8px 20px -4px rgba(14, 165, 233, 0.35);
        }

        .status-banner-unavailable {
            background: linear-gradient(135deg, #374151 0%, #4B5563 100%);
            color: #FFFFFF;
            border-radius: 14px;
            padding: 22px 28px;
            margin-bottom: 20px;
            box-shadow: 0 8px 20px -4px rgba(75, 85, 99, 0.25);
        }

        /* Metric Tile */
        .metric-tile {
            background: #F8FAFC;
            border-radius: 12px;
            padding: 16px;
            border: 1px solid #E2E8F0;
            text-align: center;
        }

        .metric-tile-label {
            font-size: 12px;
            color: #64748B;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 4px;
        }

        .metric-tile-value {
            font-size: 22px;
            color: #0F172A;
            font-weight: 800;
        }

        .metric-tile-sub {
            font-size: 11px;
            color: #94A3B8;
            margin-top: 4px;
        }

        /* Streamlit Button Styling */
        div.stButton > button:first-child {
            background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
            color: #FFFFFF;
            font-weight: 700;
            font-size: 15px;
            padding: 12px 28px;
            border-radius: 10px;
            border: none;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35);
            transition: all 0.2s ease-in-out;
            width: 100%;
        }

        div.stButton > button:first-child:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(37, 99, 235, 0.45);
        }

        /* Disclaimer box */
        .disclaimer-box {
            background: #FEF3C7;
            border-left: 4px solid #F59E0B;
            padding: 12px 16px;
            border-radius: 0 8px 8px 0;
            font-size: 12px;
            color: #92400E;
            margin-top: 14px;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #F8FAFC;
            border-right: 1px solid #E2E8F0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(title: str = APP_TITLE, subtitle: str = APP_SUBTITLE):
    """Render consistent header banner."""
    apply_custom_styles()
    st.markdown(
        f"""
        <div class="ir-header-container">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 10px;">
                <div>
                    <h1 class="ir-header-title">🚆 {title}</h1>
                    <p class="ir-header-subtitle">{subtitle}</p>
                </div>
                <div>
                    <span class="ir-badge">v{APP_VERSION}</span>
                    <span class="ir-badge" style="background: rgba(16, 185, 129, 0.3); border-color: #10B981;">● Authentic IR Data</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_card(train_status):
    """Renders prominent status card."""
    label = train_status.status_label
    color = train_status.status_color
    icon = train_status.status_badge_icon

    if "SCHEDULED" in label or "UPCOMING" in label or "YET TO DEPART" in label:
        banner_cls = "status-banner-scheduled"
        metric_title = "Scheduled Status"
        metric_val = "0"
        metric_unit = "MINS (NOT DEPARTED)"
        metric_sub = train_status.current_location_desc
    elif "DEPARTED BOARDING" in label:
        banner_cls = "status-banner-departed"
        metric_title = "Boarding Status"
        metric_val = "DEPARTED"
        metric_unit = "BOARDING STATION"
        metric_sub = train_status.current_location_desc
    elif label in ["JOURNEY COMPLETED FOR TODAY", "COMPLETED JOURNEY"]:
        banner_cls = "status-banner-unavailable"
        metric_title = "Journey Status"
        metric_val = "COMPLETED"
        metric_unit = "FOR TODAY"
        metric_sub = train_status.current_location_desc
    elif label == "ON TIME":
        banner_cls = "status-banner-on-time"
        metric_title = "Reported Delay"
        metric_val = f"{train_status.reported_delay_minutes}"
        metric_unit = "MINS"
        metric_sub = train_status.current_location_desc
    elif label == "EARLY":
        banner_cls = "status-banner-early"
        metric_title = "Reported Advantage"
        metric_val = f"{abs(train_status.reported_delay_minutes)}"
        metric_unit = "MINS EARLY"
        metric_sub = train_status.current_location_desc
    elif label == "DELAYED":
        banner_cls = "status-banner-delayed"
        metric_title = "Reported Delay"
        metric_val = f"{train_status.reported_delay_minutes}"
        metric_unit = "MINS"
        metric_sub = train_status.current_location_desc
    else:
        banner_cls = "status-banner-unavailable"
        metric_title = "Tracking Status"
        metric_val = "SCHEDULED"
        metric_unit = "FEED PENDING"
        metric_sub = train_status.current_location_desc

    st.markdown(
        f"""
        <div class="{banner_cls}">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
                <div style="flex: 1; min-width: 280px;">
                    <span style="font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; opacity: 0.9;">TRAIN OPERATIONAL STATUS</span>
                    <h2 style="font-size: 30px; font-weight: 800; margin: 4px 0; color: #FFFFFF;">{icon} {label}</h2>
                    <p style="font-size: 14px; opacity: 0.95; margin: 0; line-height: 1.5;">{train_status.status_explanation}</p>
                </div>
                <div style="text-align: right; background: rgba(0,0,0,0.22); padding: 14px 20px; border-radius: 12px; min-width: 220px;">
                    <div style="font-size: 11px; opacity: 0.85; text-transform: uppercase; letter-spacing: 0.5px;">{metric_title}</div>
                    <div style="font-size: 26px; font-weight: 800; color: #FFFFFF;">{metric_val} <span style="font-size: 13px; font-weight: 600;">{metric_unit}</span></div>
                    <div style="font-size: 12px; opacity: 0.9; margin-top: 4px;">{metric_sub}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

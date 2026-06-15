"""
HealthWise — Medication & Wellness Tracker
Main Streamlit application entry point.
"""

import streamlit as st
from datetime import datetime, date
import pandas as pd

from database import init_db
from utils.styling import inject_custom_css
from pages_modules import dashboard, medications, wellness, insights, family, chatbot, lookup


st.set_page_config(
    page_title="HealthWise — Medication & Wellness Tracker",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()
init_db()


if "active_profile" not in st.session_state:
    st.session_state.active_profile = "Me"

if "profiles" not in st.session_state:
    st.session_state.profiles = ["Me"]


with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <span class="brand-icon">💊</span>
            <span class="brand-text">HealthWise</span>
        </div>
        <p class="brand-tagline">Your personal medication &amp; wellness companion</p>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    profile = st.selectbox(
        "👤 Viewing profile",
        options=st.session_state.profiles,
        index=st.session_state.profiles.index(st.session_state.active_profile),
    )
    st.session_state.active_profile = profile

    with st.expander("➕ Add family member"):
        new_member = st.text_input("Name", key="new_member_name")
        if st.button("Add member", use_container_width=True):
            if new_member and new_member not in st.session_state.profiles:
                st.session_state.profiles.append(new_member)
                st.success(f"Added {new_member}")
                st.rerun()

    st.markdown("---")

    page = st.radio(
        "Navigate",
        [
            "🏠 Dashboard",
            "💊 Medications",
            "🏃 Wellness Tracker",
            "📊 Health Insights",
            "👨‍👩‍👧 Family Overview",
            "🔎 Health Info Lookup",
            "🤖 AI Health Assistant",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        """
        <div class="disclaimer-box">
        ⚠️ <b>Medical Disclaimer</b><br>
        HealthWise is for informational and personal-tracking purposes only.
        It is <b>not</b> a substitute for professional medical advice, diagnosis,
        or treatment. Always consult a qualified healthcare provider.
        </div>
        """,
        unsafe_allow_html=True,
    )

if page == "🏠 Dashboard":
    dashboard.render()
elif page == "💊 Medications":
    medications.render()
elif page == "🏃 Wellness Tracker":
    wellness.render()
elif page == "📊 Health Insights":
    insights.render()
elif page == "👨‍👩‍👧 Family Overview":
    family.render()
elif page == "🔎 Health Info Lookup":
    lookup.render()
elif page == "🤖 AI Health Assistant":
    chatbot.render()

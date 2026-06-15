"""
pages_modules/family.py
Family/caregiver overview — compare profiles at a glance.
"""

import streamlit as st
import pandas as pd

from database import get_medications, get_latest_wellness, calculate_adherence


def render():
    st.markdown('<div class="page-title">👨‍👩‍👧 Family Health Overview</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">A caregiver-friendly snapshot of everyone\'s health status</div>',
        unsafe_allow_html=True,
    )

    profiles = st.session_state.profiles

    if len(profiles) == 1:
        st.info(
            "You're currently only tracking one profile (**Me**). "
            "Add family members from the sidebar (➕ Add family member) "
            "to see a combined overview here — useful for parents tracking "
            "children's or elderly relatives' health."
        )

    rows = []
    for p in profiles:
        meds_df = get_medications(p)
        adherence = calculate_adherence(p, days=7)
        latest = get_latest_wellness(p)

        last_log_date = latest.iloc[0]["log_date"] if not latest.empty else "—"
        last_steps = latest.iloc[0]["steps"] if not latest.empty else "—"
        last_sleep = latest.iloc[0]["sleep_hours"] if not latest.empty else "—"

        rows.append({
            "Profile": p,
            "Active Medications": len(meds_df),
            "7-Day Adherence": f"{adherence}%" if adherence is not None else "No data",
            "Last Logged Date": last_log_date,
            "Last Steps": last_steps,
            "Last Sleep (hrs)": last_sleep,
        })

    summary_df = pd.DataFrame(rows)
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("#### 🔔 Caregiver Alerts")

    alerts = []
    for p in profiles:
        adherence = calculate_adherence(p, days=7)
        if adherence is not None and adherence < 80:
            alerts.append(f"⚠️ **{p}**: Medication adherence is {adherence}% (below 80% target).")

        meds_df = get_medications(p)
        if not meds_df.empty:
            from utils.medical_data import check_interactions
            warnings = check_interactions(meds_df["name"].tolist())
            for w in warnings:
                alerts.append(
                    f"🚨 **{p}**: Possible interaction between {w['drug_a'].title()} "
                    f"and {w['drug_b'].title()} ({w['severity']} severity)."
                )

    if alerts:
        for a in alerts:
            st.warning(a)
    else:
        st.success("✅ No alerts — everything looks on track!")

    st.caption(
        "💡 This overview is designed for caregivers managing health for multiple "
        "family members (e.g., parents, children, or elderly relatives) from one account."
    )

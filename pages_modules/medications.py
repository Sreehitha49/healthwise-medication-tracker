"""
pages_modules/medications.py
Medication management: add, view, edit, interaction checks, adherence history.
"""

import streamlit as st
import pandas as pd
from datetime import date, datetime

from database import (
    add_medication, get_medications, deactivate_medication,
    delete_medication, get_medication_logs, calculate_adherence
)
from utils.styling import badge
from utils.medical_data import check_interactions


def render():
    profile = st.session_state.active_profile

    st.markdown('<div class="page-title">💊 Medication Tracker</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="page-subtitle">Manage medications and reminders for {profile}</div>',
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3 = st.tabs(["📋 My Medications", "➕ Add Medication", "📈 Adherence History"])

    # ---------------- Tab 1: List medications ----------------
    with tab1:
        meds_df = get_medications(profile)

        if meds_df.empty:
            st.info("No medications added yet. Use the **Add Medication** tab to get started.")
        else:
            # Interaction check across all active medications
            warnings = check_interactions(meds_df["name"].tolist())
            if warnings:
                st.warning("⚠️ **Potential Medication Interactions Detected**")
                for w in warnings:
                    sev_badge = "danger" if w["severity"] == "high" else "warning"
                    st.markdown(
                        f"{badge(w['severity'].upper(), sev_badge)} "
                        f"**{w['drug_a'].title()}** + **{w['drug_b'].title()}**: {w['description']}",
                        unsafe_allow_html=True,
                    )
                st.caption("⚠️ This is a basic demo check, not a clinical interaction database. "
                           "Always confirm with a pharmacist or doctor.")
                st.markdown("---")

            for _, med in meds_df.iterrows():
                with st.container():
                    st.markdown('<div class="med-card">', unsafe_allow_html=True)
                    c1, c2, c3 = st.columns([3, 2, 1])
                    with c1:
                        st.markdown(f'<div class="med-name">{med["name"]}</div>', unsafe_allow_html=True)
                        st.markdown(
                            f'<div class="med-meta">Dosage: {med["dosage"]} | '
                            f'Frequency: {med["frequency"]}</div>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f'<div class="med-meta">⏰ Times: {med["times"]}</div>',
                            unsafe_allow_html=True,
                        )
                        if med["notes"]:
                            st.markdown(f'<div class="med-meta">📝 {med["notes"]}</div>', unsafe_allow_html=True)
                    with c2:
                        st.markdown(f'<div class="med-meta">Start: {med["start_date"]}</div>', unsafe_allow_html=True)
                        if med["end_date"] and med["end_date"] != "None":
                            st.markdown(f'<div class="med-meta">End: {med["end_date"]}</div>', unsafe_allow_html=True)
                    with c3:
                        if st.button("🗑️ Delete", key=f"del_{med['id']}"):
                            delete_medication(med["id"])
                            st.rerun()
                        if st.button("⏸️ Pause", key=f"pause_{med['id']}"):
                            deactivate_medication(med["id"])
                            st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

    # ---------------- Tab 2: Add medication form ----------------
    with tab2:
        st.markdown("#### Add a new medication")

        with st.form("add_med_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Medication name *", placeholder="e.g., Metformin")
                dosage = st.text_input("Dosage", placeholder="e.g., 500mg")
                frequency = st.selectbox(
                    "Frequency",
                    ["Once daily", "Twice daily", "Three times daily",
                     "Four times daily", "As needed", "Weekly"]
                )
            with c2:
                start_date = st.date_input("Start date", value=date.today())
                end_date = st.date_input("End date (optional)", value=None)
                notes = st.text_area("Notes", placeholder="e.g., Take after meals")

            st.markdown("**Reminder times** (set times based on frequency)")
            freq_to_count = {
                "Once daily": 1, "Twice daily": 2, "Three times daily": 3,
                "Four times daily": 4, "As needed": 0, "Weekly": 1
            }
            n_times = freq_to_count.get(frequency, 1)
            time_cols = st.columns(max(n_times, 1)) if n_times > 0 else []
            times_list = []
            default_times = ["08:00", "14:00", "20:00", "22:00"]
            for i in range(n_times):
                with time_cols[i]:
                    t = st.time_input(f"Time {i+1}", value=datetime.strptime(default_times[i], "%H:%M").time(),
                                       key=f"time_{i}")
                    times_list.append(t.strftime("%H:%M"))

            submitted = st.form_submit_button("➕ Add Medication", use_container_width=True)

            if submitted:
                if not name.strip():
                    st.error("Medication name is required.")
                else:
                    add_medication(
                        profile, name.strip(), dosage.strip(), frequency,
                        ",".join(times_list), start_date,
                        str(end_date) if end_date else None, notes.strip()
                    )
                    st.success(f"✅ Added {name} to your medication list!")
                    st.rerun()

    # ---------------- Tab 3: Adherence history ----------------
    with tab3:
        st.markdown("#### Medication Adherence History")

        logs_df = get_medication_logs(profile, start_date=None)
        adherence_7 = calculate_adherence(profile, days=7)
        adherence_30 = calculate_adherence(profile, days=30)

        c1, c2 = st.columns(2)
        with c1:
            st.metric("7-Day Adherence", f"{adherence_7}%" if adherence_7 is not None else "No data")
        with c2:
            st.metric("30-Day Adherence", f"{adherence_30}%" if adherence_30 is not None else "No data")

        if logs_df.empty:
            st.info("No medication logs yet. Mark medications as taken from the Dashboard to build history.")
        else:
            logs_df["log_date"] = pd.to_datetime(logs_df["log_date"])
            summary = logs_df.groupby([logs_df["log_date"].dt.date, "status"]).size().unstack(fill_value=0)
            st.bar_chart(summary)

            st.markdown("#### Recent Logs")
            display_df = logs_df.sort_values("log_date", ascending=False).head(20)[
                ["log_date", "scheduled_time", "status"]
            ]
            st.dataframe(display_df, use_container_width=True, hide_index=True)

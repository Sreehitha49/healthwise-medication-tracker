"""
pages_modules/dashboard.py
Main dashboard: overview of medications, wellness, and goals.
"""

import streamlit as st
import pandas as pd
from datetime import date, datetime, time as dtime

from database import (
    get_medications, get_today_log_status, log_medication_status,
    calculate_adherence, get_latest_wellness, get_goals, get_wellness_logs
)
from utils.styling import stat_card, badge
from utils.medical_data import HEALTHY_RANGES


def render():
    profile = st.session_state.active_profile
    today = date.today()

    st.markdown(f'<div class="page-title">🏠 Welcome back, {profile}!</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="page-subtitle">Here\'s your health summary for {today.strftime("%A, %d %B %Y")}</div>',
        unsafe_allow_html=True,
    )

    # ---------------- Top stat row ----------------
    meds_df = get_medications(profile)
    adherence = calculate_adherence(profile, days=7)
    latest_wellness = get_latest_wellness(profile)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            stat_card("Active Medications", len(meds_df), icon="💊"),
            unsafe_allow_html=True,
        )

    with col2:
        adherence_display = f"{adherence}%" if adherence is not None else "—"
        delta_type = "positive" if (adherence or 0) >= 80 else "negative" if adherence is not None else "neutral"
        st.markdown(
            stat_card("7-Day Adherence", adherence_display,
                      delta="Goal: 80%+" if adherence is not None else "No data yet",
                      delta_type=delta_type, icon="✅"),
            unsafe_allow_html=True,
        )

    with col3:
        steps_today = "—"
        if not latest_wellness.empty and latest_wellness.iloc[0]["log_date"] == str(today):
            steps_today = int(latest_wellness.iloc[0]["steps"] or 0)
        st.markdown(
            stat_card("Today's Steps", steps_today, icon="🚶"),
            unsafe_allow_html=True,
        )

    with col4:
        sleep_today = "—"
        if not latest_wellness.empty and latest_wellness.iloc[0]["log_date"] == str(today):
            sh = latest_wellness.iloc[0]["sleep_hours"]
            sleep_today = f"{sh} hrs" if sh else "—"
        st.markdown(
            stat_card("Last Sleep", sleep_today, icon="🛌"),
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------------- Today's medication schedule ----------------
    st.markdown('<div class="section-header">💊 Today\'s Medication Schedule</div>', unsafe_allow_html=True)

    if meds_df.empty:
        st.info("No medications added yet. Go to the **Medications** tab to add your first medication.")
    else:
        schedule_rows = []
        for _, med in meds_df.iterrows():
            times = [t.strip() for t in (med["times"] or "").split(",") if t.strip()]
            for t in times:
                schedule_rows.append({
                    "med_id": med["id"],
                    "name": med["name"],
                    "dosage": med["dosage"],
                    "time": t,
                })

        schedule_rows.sort(key=lambda r: r["time"])

        if not schedule_rows:
            st.info("Your medications don't have scheduled times set. Edit them in the Medications tab.")
        else:
            for row in schedule_rows:
                status = get_today_log_status(profile, row["med_id"], row["time"])
                c1, c2, c3, c4 = st.columns([1, 3, 2, 2])
                with c1:
                    st.markdown(f"**🕐 {row['time']}**")
                with c2:
                    st.markdown(f"**{row['name']}** — {row['dosage']}")
                with c3:
                    if status == "taken":
                        st.markdown(badge("✅ Taken", "success"), unsafe_allow_html=True)
                    elif status == "skipped":
                        st.markdown(badge("⏭️ Skipped", "warning"), unsafe_allow_html=True)
                    elif status == "missed":
                        st.markdown(badge("❌ Missed", "danger"), unsafe_allow_html=True)
                    else:
                        st.markdown(badge("⏳ Pending", "info"), unsafe_allow_html=True)
                with c4:
                    btn_cols = st.columns(2)
                    with btn_cols[0]:
                        if st.button("Mark taken", key=f"take_{row['med_id']}_{row['time']}"):
                            log_medication_status(profile, row["med_id"], row["time"], "taken")
                            st.rerun()
                    with btn_cols[1]:
                        if st.button("Skip", key=f"skip_{row['med_id']}_{row['time']}"):
                            log_medication_status(profile, row["med_id"], row["time"], "skipped")
                            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------------- Goals progress ----------------
    st.markdown('<div class="section-header">🎯 Goal Progress</div>', unsafe_allow_html=True)

    goals_df = get_goals(profile)
    wellness_df = get_wellness_logs(profile, days=1)
    latest_row = wellness_df.iloc[-1] if not wellness_df.empty else None

    if goals_df.empty:
        st.info("No goals set yet. Visit **Health Insights** to set wellness goals.")
    else:
        gc = st.columns(len(goals_df))
        for i, (_, goal) in enumerate(goals_df.iterrows()):
            with gc[i]:
                current = 0
                unit = ""
                if goal["goal_type"] == "steps" and latest_row is not None:
                    current = latest_row["steps"] or 0
                    unit = "steps"
                elif goal["goal_type"] == "water" and latest_row is not None:
                    current = latest_row["water_glasses"] or 0
                    unit = "glasses"
                elif goal["goal_type"] == "sleep" and latest_row is not None:
                    current = latest_row["sleep_hours"] or 0
                    unit = "hrs"
                elif goal["goal_type"] == "weight" and latest_row is not None:
                    current = latest_row["weight_kg"] or 0
                    unit = "kg"

                target = goal["target_value"]
                progress = min(current / target, 1.0) if target else 0

                st.markdown(f"**{goal['goal_type'].title()} Goal**")
                st.progress(progress)
                st.caption(f"{current} / {target} {unit}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------------- Quick wellness check-in ----------------
    st.markdown('<div class="section-header">⚡ Quick Check-in</div>', unsafe_allow_html=True)
    st.caption("Log today's wellness data quickly. For detailed entries, use the Wellness Tracker tab.")

    with st.form("quick_checkin"):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            steps = st.number_input("Steps", min_value=0, max_value=100000, value=0, step=500)
        with c2:
            water = st.number_input("Water (glasses)", min_value=0, max_value=20, value=0)
        with c3:
            sleep = st.number_input("Sleep (hrs)", min_value=0.0, max_value=24.0, value=0.0, step=0.5)
        with c4:
            mood = st.selectbox("Mood", ["😊 Great", "🙂 Good", "😐 Okay", "😔 Low", "😣 Bad"])

        submitted = st.form_submit_button("Save today's check-in", use_container_width=True)
        if submitted:
            from database import add_wellness_log
            add_wellness_log(
                profile, today, steps or None, water or None, sleep or None,
                None, mood, None, None, None
            )
            st.success("Saved today's check-in!")
            st.rerun()

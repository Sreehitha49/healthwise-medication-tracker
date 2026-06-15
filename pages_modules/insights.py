"""
pages_modules/insights.py
Health insights, goal-setting, and personalized recommendations.
"""

import streamlit as st
import pandas as pd
from datetime import date, timedelta

from database import get_wellness_logs, set_goal, get_goals, calculate_adherence, get_medication_logs
from utils.medical_data import get_diet_tips, HEALTHY_RANGES


def render():
    profile = st.session_state.active_profile

    st.markdown('<div class="page-title">📊 Health Insights & Goals</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="page-subtitle">Personalized analytics and recommendations for {profile}</div>',
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3, tab4 = st.tabs(["🧠 Insights", "🎯 Set Goals", "🍛 Indian Diet Tips", "📄 Export Report"])

    df = get_wellness_logs(profile, days=30)

    # ---------------- Tab 1: Insights ----------------
    with tab1:
        if df.empty:
            st.info("Not enough data yet. Log your wellness data for a few days to see insights.")
        else:
            df["log_date"] = pd.to_datetime(df["log_date"])

            insights = []

            # Steps insight
            if df["steps"].notna().any():
                avg_steps = df["steps"].mean()
                target = HEALTHY_RANGES["steps"]["ideal"]
                if avg_steps < HEALTHY_RANGES["steps"]["min"]:
                    insights.append(("🚶", "warning",
                        f"Your average daily steps ({avg_steps:.0f}) are below the recommended "
                        f"minimum of {HEALTHY_RANGES['steps']['min']:,}. Try adding short walks to your day."))
                elif avg_steps < target:
                    insights.append(("🚶", "info",
                        f"You're averaging {avg_steps:.0f} steps/day — getting close to the "
                        f"{target:,} step target! A bit more activity could help you reach it."))
                else:
                    insights.append(("🚶", "success",
                        f"Great job! You're averaging {avg_steps:.0f} steps/day, meeting the "
                        f"recommended target of {target:,}."))

            # Sleep insight
            if df["sleep_hours"].notna().any():
                avg_sleep = df["sleep_hours"].mean()
                if avg_sleep < HEALTHY_RANGES["sleep_hours"]["min"]:
                    insights.append(("🛌", "warning",
                        f"Your average sleep ({avg_sleep:.1f} hrs) is below the recommended "
                        f"{HEALTHY_RANGES['sleep_hours']['min']}-8 hours. Insufficient sleep can "
                        f"affect mood, focus, and overall health."))
                else:
                    insights.append(("🛌", "success",
                        f"You're averaging {avg_sleep:.1f} hours of sleep — within the healthy range."))

            # Water insight
            if df["water_glasses"].notna().any():
                avg_water = df["water_glasses"].mean()
                if avg_water < HEALTHY_RANGES["water_glasses"]["min"]:
                    insights.append(("💧", "warning",
                        f"You're averaging {avg_water:.1f} glasses of water/day — below the "
                        f"recommended {HEALTHY_RANGES['water_glasses']['min']}+ glasses. "
                        f"Try keeping a water bottle handy as a reminder."))
                else:
                    insights.append(("💧", "success",
                        f"Good hydration! Averaging {avg_water:.1f} glasses/day."))

            # Heart rate insight
            if df["heart_rate"].notna().any():
                avg_hr = df["heart_rate"].mean()
                hr_range = HEALTHY_RANGES["heart_rate"]
                if avg_hr > hr_range["max"]:
                    insights.append(("❤️", "warning",
                        f"Your average resting heart rate ({avg_hr:.0f} bpm) is above the "
                        f"typical healthy range ({hr_range['min']}-{hr_range['max']} bpm). "
                        f"Consider discussing this with a healthcare provider."))
                elif avg_hr < hr_range["min"]:
                    insights.append(("❤️", "info",
                        f"Your average resting heart rate ({avg_hr:.0f} bpm) is below the "
                        f"typical range. This can be normal for athletes, but mention it to "
                        f"your doctor if you have concerns."))
                else:
                    insights.append(("❤️", "success",
                        f"Your average resting heart rate ({avg_hr:.0f} bpm) is within the "
                        f"typical healthy range."))

            # Adherence insight
            adherence = calculate_adherence(profile, days=7)
            if adherence is not None:
                if adherence >= 80:
                    insights.append(("✅", "success",
                        f"Excellent medication adherence: {adherence}% over the last 7 days!"))
                else:
                    insights.append(("⚠️", "warning",
                        f"Medication adherence is {adherence}% over the last 7 days — below "
                        f"the 80% target. Try setting more reminders or adjusting timing."))

            # Weight trend
            weight_df = df.dropna(subset=["weight_kg"])
            if len(weight_df) >= 2:
                change = weight_df.iloc[-1]["weight_kg"] - weight_df.iloc[0]["weight_kg"]
                if abs(change) >= 0.5:
                    direction = "increased" if change > 0 else "decreased"
                    insights.append(("⚖️", "info",
                        f"Your weight has {direction} by {abs(change):.1f} kg over this period."))

            if not insights:
                st.info("Log more wellness data (steps, sleep, water, heart rate) to unlock insights.")
            else:
                for icon, kind, text in insights:
                    if kind == "success":
                        st.success(f"{icon} {text}")
                    elif kind == "warning":
                        st.warning(f"{icon} {text}")
                    else:
                        st.info(f"{icon} {text}")

    # ---------------- Tab 2: Set goals ----------------
    with tab2:
        st.markdown("#### Set wellness goals")
        current_goals = get_goals(profile)
        if not current_goals.empty:
            st.markdown("**Current active goals:**")
            for _, g in current_goals.iterrows():
                st.markdown(f"- **{g['goal_type'].title()}**: target {g['target_value']} by {g['target_date']}")
            st.markdown("---")

        with st.form("goal_form"):
            goal_type = st.selectbox("Goal type", ["steps", "water", "sleep", "weight"])

            defaults = {"steps": 10000, "water": 8, "sleep": 8, "weight": 70}
            target_value = st.number_input(
                "Target value",
                min_value=0.0,
                value=float(defaults[goal_type]),
                step=1.0 if goal_type != "weight" else 0.5,
            )

            target_date = st.date_input("Target date", value=date.today() + timedelta(days=30))

            submitted = st.form_submit_button("🎯 Set Goal", use_container_width=True)
            if submitted:
                set_goal(profile, goal_type, target_value, date.today(), target_date)
                st.success(f"Goal set: {goal_type} target of {target_value} by {target_date}")
                st.rerun()

    # ---------------- Tab 3: Indian diet tips ----------------
    with tab3:
        st.markdown("#### Personalized Indian Dietary Recommendations")
        st.caption("Select a focus area to get general dietary guidance suited to Indian eating patterns.")

        condition = st.selectbox(
            "Focus area",
            ["general_wellness", "diabetes", "hypertension", "weight_management"],
            format_func=lambda x: {
                "general_wellness": "General Wellness",
                "diabetes": "Diabetes-Friendly",
                "hypertension": "Blood Pressure-Friendly",
                "weight_management": "Weight Management",
            }[x],
        )

        tips = get_diet_tips(condition)
        for tip in tips:
            st.markdown(f"- {tip}")

        st.info(
            "ℹ️ These are general dietary suggestions, not a personalized medical diet plan. "
            "Consult a registered dietitian or doctor for advice tailored to your health conditions."
        )

    # ---------------- Tab 4: Export report ----------------
    with tab4:
        st.markdown("#### Export Your Health Report")

        wellness_export = get_wellness_logs(profile, days=90)
        med_logs_export = get_medication_logs(profile)

        c1, c2 = st.columns(2)
        with c1:
            if not wellness_export.empty:
                csv = wellness_export.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "⬇️ Download Wellness Data (CSV)",
                    data=csv,
                    file_name=f"{profile}_wellness_data.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            else:
                st.caption("No wellness data to export yet.")

        with c2:
            if not med_logs_export.empty:
                csv2 = med_logs_export.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "⬇️ Download Medication History (CSV)",
                    data=csv2,
                    file_name=f"{profile}_medication_history.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            else:
                st.caption("No medication history to export yet.")

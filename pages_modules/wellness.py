"""
pages_modules/wellness.py
Wellness/fitness data entry and trend visualizations.
"""

import streamlit as st
import pandas as pd
from datetime import date

from database import add_wellness_log, get_wellness_logs
from utils.medical_data import HEALTHY_RANGES


def render():
    profile = st.session_state.active_profile

    st.markdown('<div class="page-title">🏃 Wellness Tracker</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="page-subtitle">Log daily activity, sleep, and vitals for {profile}</div>',
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3 = st.tabs(["📝 Log Today", "📊 Trends", "📂 Import Data"])

    # ---------------- Tab 1: Manual entry ----------------
    with tab1:
        with st.form("wellness_form"):
            log_date = st.date_input("Date", value=date.today())

            c1, c2, c3 = st.columns(3)
            with c1:
                steps = st.number_input("Steps walked", min_value=0, max_value=100000, value=0, step=100)
                water_glasses = st.number_input("Water (glasses, 250ml)", min_value=0, max_value=20, value=0)
            with c2:
                sleep_hours = st.number_input("Sleep (hours)", min_value=0.0, max_value=24.0, value=0.0, step=0.5)
                heart_rate = st.number_input("Resting heart rate (bpm)", min_value=0, max_value=220, value=0)
            with c3:
                weight_kg = st.number_input("Weight (kg)", min_value=0.0, max_value=300.0, value=0.0, step=0.1)
                calories = st.number_input("Calories consumed", min_value=0, max_value=10000, value=0, step=50)

            mood = st.select_slider(
                "Mood today",
                options=["😣 Bad", "😔 Low", "😐 Okay", "🙂 Good", "😊 Great"],
                value="🙂 Good",
            )
            notes = st.text_area("Notes (optional)")

            submitted = st.form_submit_button("💾 Save Entry", use_container_width=True)
            if submitted:
                add_wellness_log(
                    profile, log_date,
                    steps or None, water_glasses or None, sleep_hours or None,
                    weight_kg or None, mood, calories or None, heart_rate or None, notes
                )
                st.success(f"✅ Saved wellness entry for {log_date}")
                st.rerun()

    # ---------------- Tab 2: Trends ----------------
    with tab2:
        days_range = st.select_slider("Show data for the last:", options=[7, 14, 30, 60, 90], value=30)
        df = get_wellness_logs(profile, days=days_range)

        if df.empty:
            st.info("No wellness data logged yet. Add entries in the **Log Today** tab.")
        else:
            df["log_date"] = pd.to_datetime(df["log_date"])
            df = df.sort_values("log_date")
            df_indexed = df.set_index("log_date")

            st.markdown("#### 🚶 Steps")
            if df_indexed["steps"].notna().any():
                st.line_chart(df_indexed["steps"])
                avg_steps = df_indexed["steps"].mean()
                target = HEALTHY_RANGES["steps"]["ideal"]
                st.caption(f"Average: {avg_steps:.0f} steps/day | Recommended target: {target:,} steps/day")
            else:
                st.caption("No step data logged.")

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### 🛌 Sleep Hours")
                if df_indexed["sleep_hours"].notna().any():
                    st.line_chart(df_indexed["sleep_hours"])
                    avg_sleep = df_indexed["sleep_hours"].mean()
                    st.caption(f"Average: {avg_sleep:.1f} hrs/night | Recommended: 7-8 hrs/night")
                else:
                    st.caption("No sleep data logged.")

            with c2:
                st.markdown("#### 💧 Water Intake")
                if df_indexed["water_glasses"].notna().any():
                    st.line_chart(df_indexed["water_glasses"])
                    avg_water = df_indexed["water_glasses"].mean()
                    st.caption(f"Average: {avg_water:.1f} glasses/day | Recommended: 8 glasses/day")
                else:
                    st.caption("No water intake data logged.")

            c3, c4 = st.columns(2)
            with c3:
                st.markdown("#### ⚖️ Weight (kg)")
                if df_indexed["weight_kg"].notna().any():
                    st.line_chart(df_indexed["weight_kg"].dropna())
                else:
                    st.caption("No weight data logged.")

            with c4:
                st.markdown("#### ❤️ Resting Heart Rate (bpm)")
                if df_indexed["heart_rate"].notna().any():
                    st.line_chart(df_indexed["heart_rate"].dropna())
                    hr_range = HEALTHY_RANGES["heart_rate"]
                    st.caption(f"Healthy resting range for most adults: {hr_range['min']}-{hr_range['max']} bpm")
                else:
                    st.caption("No heart rate data logged.")

            st.markdown("#### 😊 Mood Trend")
            if df_indexed["mood"].notna().any():
                mood_counts = df_indexed["mood"].value_counts()
                st.bar_chart(mood_counts)
            else:
                st.caption("No mood data logged.")

            with st.expander("📋 View raw data"):
                st.dataframe(df.sort_values("log_date", ascending=False), use_container_width=True, hide_index=True)

    # ---------------- Tab 3: CSV/JSON/XML import ----------------
    with tab3:
        st.markdown("#### Import wellness data from a file")
        st.caption(
            "Upload a CSV, JSON, or XML export from a fitness app/Google Fit with fields: "
            "`log_date, steps, water_glasses, sleep_hours, weight_kg, calories, heart_rate, mood, notes`"
        )

        with st.expander("ℹ️ Sample XML format"):
            st.code(
                '''<records>
  <record log_date="2026-06-10" steps="8200" water_glasses="7"
          sleep_hours="7.5" weight_kg="68.2" calories="2100"
          heart_rate="72" mood="🙂 Good" notes="Morning walk"/>
  <record log_date="2026-06-11" steps="6400" water_glasses="6"
          sleep_hours="6.0" weight_kg="68.0" calories="1950"
          heart_rate="75" mood="😐 Okay" notes=""/>
</records>''',
                language="xml",
            )

        uploaded_file = st.file_uploader("Choose a file", type=["csv", "json", "xml"])

        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith(".csv"):
                    import_df = pd.read_csv(uploaded_file)
                elif uploaded_file.name.endswith(".xml"):
                    import_df = _parse_xml_wellness(uploaded_file)
                else:
                    import_df = pd.read_json(uploaded_file)

                if import_df.empty:
                    st.warning("No records found in the uploaded file.")
                else:
                    st.write("Preview:")
                    st.dataframe(import_df.head(10), use_container_width=True)

                    if st.button("📥 Import this data", use_container_width=True):
                        count = 0
                        for _, row in import_df.iterrows():
                            add_wellness_log(
                                profile,
                                row.get("log_date", date.today()),
                                row.get("steps"), row.get("water_glasses"),
                                row.get("sleep_hours"), row.get("weight_kg"),
                                row.get("mood", "🙂 Good"), row.get("calories"),
                                row.get("heart_rate"), row.get("notes", "")
                            )
                            count += 1
                        st.success(f"✅ Imported {count} records!")
                        st.rerun()

            except Exception as e:
                st.error(f"Could not read file: {e}")


def _parse_xml_wellness(uploaded_file):
    """
    Parse an XML wellness export into a DataFrame.
    Supports a simple <records><record attr="value" .../></records> structure,
    with values either as attributes or as child elements.
    """
    import xml.etree.ElementTree as ET

    tree = ET.parse(uploaded_file)
    root = tree.getroot()

    fields = ["log_date", "steps", "water_glasses", "sleep_hours",
              "weight_kg", "calories", "heart_rate", "mood", "notes"]
    numeric_fields = ["steps", "water_glasses", "sleep_hours",
                      "weight_kg", "calories", "heart_rate"]

    rows = []
    # Accept <record> elements anywhere under the root
    for rec in root.iter("record"):
        row = {}
        for field in fields:
            value = rec.attrib.get(field)
            if value is None:
                child = rec.find(field)
                value = child.text if child is not None else None
            if value is not None and field in numeric_fields:
                try:
                    value = float(value)
                    if field in ("steps", "water_glasses", "calories", "heart_rate"):
                        value = int(value)
                except (TypeError, ValueError):
                    value = None
            row[field] = value
        rows.append(row)

    return pd.DataFrame(rows)

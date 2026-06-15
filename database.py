"""
database.py
SQLite database setup and CRUD helpers for HealthWise.
"""

import sqlite3
import os
from datetime import datetime, date
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "healthwise.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS medications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile TEXT NOT NULL,
            name TEXT NOT NULL,
            dosage TEXT,
            frequency TEXT,
            times TEXT,            -- comma separated HH:MM
            start_date TEXT,
            end_date TEXT,
            notes TEXT,
            active INTEGER DEFAULT 1,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS medication_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile TEXT NOT NULL,
            medication_id INTEGER NOT NULL,
            scheduled_time TEXT,
            taken_at TEXT,
            status TEXT,           -- 'taken', 'missed', 'skipped'
            log_date TEXT,
            FOREIGN KEY (medication_id) REFERENCES medications (id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS wellness_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile TEXT NOT NULL,
            log_date TEXT NOT NULL,
            steps INTEGER,
            water_glasses INTEGER,
            sleep_hours REAL,
            weight_kg REAL,
            mood TEXT,
            calories INTEGER,
            heart_rate INTEGER,
            notes TEXT,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile TEXT NOT NULL,
            goal_type TEXT NOT NULL,   -- steps, water, sleep, weight
            target_value REAL,
            start_date TEXT,
            target_date TEXT,
            active INTEGER DEFAULT 1
        )
    """)

    conn.commit()
    conn.close()


# ------------------------------------------------------------------
# Medication CRUD
# ------------------------------------------------------------------
def add_medication(profile, name, dosage, frequency, times, start_date, end_date, notes):
    conn = get_connection()
    conn.execute(
        """INSERT INTO medications
           (profile, name, dosage, frequency, times, start_date, end_date, notes, active, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)""",
        (profile, name, dosage, frequency, times, str(start_date), str(end_date), notes,
         datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_medications(profile, active_only=True):
    conn = get_connection()
    query = "SELECT * FROM medications WHERE profile = ?"
    if active_only:
        query += " AND active = 1"
    df = pd.read_sql_query(query, conn, params=(profile,))
    conn.close()
    return df


def deactivate_medication(med_id):
    conn = get_connection()
    conn.execute("UPDATE medications SET active = 0 WHERE id = ?", (med_id,))
    conn.commit()
    conn.close()


def delete_medication(med_id):
    conn = get_connection()
    conn.execute("DELETE FROM medications WHERE id = ?", (med_id,))
    conn.execute("DELETE FROM medication_logs WHERE medication_id = ?", (med_id,))
    conn.commit()
    conn.close()


# ------------------------------------------------------------------
# Medication log CRUD
# ------------------------------------------------------------------
def log_medication_status(profile, medication_id, scheduled_time, status, log_date=None):
    conn = get_connection()
    log_date = log_date or str(date.today())
    # Remove existing log for the same med/time/date to avoid duplicates
    conn.execute(
        """DELETE FROM medication_logs
           WHERE medication_id = ? AND scheduled_time = ? AND log_date = ?""",
        (medication_id, scheduled_time, log_date),
    )
    conn.execute(
        """INSERT INTO medication_logs
           (profile, medication_id, scheduled_time, taken_at, status, log_date)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (profile, medication_id, scheduled_time,
         datetime.now().isoformat() if status == "taken" else None,
         status, log_date),
    )
    conn.commit()
    conn.close()


def get_medication_logs(profile, start_date=None, end_date=None):
    conn = get_connection()
    query = "SELECT * FROM medication_logs WHERE profile = ?"
    params = [profile]
    if start_date:
        query += " AND log_date >= ?"
        params.append(str(start_date))
    if end_date:
        query += " AND log_date <= ?"
        params.append(str(end_date))
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def get_today_log_status(profile, medication_id, scheduled_time, log_date=None):
    conn = get_connection()
    log_date = log_date or str(date.today())
    cur = conn.execute(
        """SELECT status FROM medication_logs
           WHERE profile = ? AND medication_id = ? AND scheduled_time = ? AND log_date = ?""",
        (profile, medication_id, scheduled_time, log_date),
    )
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


def calculate_adherence(profile, days=7):
    conn = get_connection()
    query = """
        SELECT status, COUNT(*) as cnt FROM medication_logs
        WHERE profile = ? AND log_date >= date('now', ?)
        GROUP BY status
    """
    df = pd.read_sql_query(query, conn, params=(profile, f"-{days} days"))
    conn.close()
    if df.empty:
        return None
    total = df["cnt"].sum()
    taken = df.loc[df["status"] == "taken", "cnt"].sum()
    return round((taken / total) * 100, 1) if total > 0 else None


# ------------------------------------------------------------------
# Wellness logs CRUD
# ------------------------------------------------------------------
def add_wellness_log(profile, log_date, steps, water_glasses, sleep_hours,
                      weight_kg, mood, calories, heart_rate, notes):
    conn = get_connection()
    # Replace existing entry for the same day
    conn.execute(
        "DELETE FROM wellness_logs WHERE profile = ? AND log_date = ?",
        (profile, str(log_date)),
    )
    conn.execute(
        """INSERT INTO wellness_logs
           (profile, log_date, steps, water_glasses, sleep_hours, weight_kg,
            mood, calories, heart_rate, notes, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (profile, str(log_date), steps, water_glasses, sleep_hours, weight_kg,
         mood, calories, heart_rate, notes, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_wellness_logs(profile, days=30):
    conn = get_connection()
    query = """
        SELECT * FROM wellness_logs
        WHERE profile = ? AND log_date >= date('now', ?)
        ORDER BY log_date ASC
    """
    df = pd.read_sql_query(query, conn, params=(profile, f"-{days} days"))
    conn.close()
    return df


def get_latest_wellness(profile):
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM wellness_logs WHERE profile = ? ORDER BY log_date DESC LIMIT 1",
        conn, params=(profile,)
    )
    conn.close()
    return df


# ------------------------------------------------------------------
# Goals CRUD
# ------------------------------------------------------------------
def set_goal(profile, goal_type, target_value, start_date, target_date):
    conn = get_connection()
    conn.execute(
        "UPDATE goals SET active = 0 WHERE profile = ? AND goal_type = ?",
        (profile, goal_type),
    )
    conn.execute(
        """INSERT INTO goals (profile, goal_type, target_value, start_date, target_date, active)
           VALUES (?, ?, ?, ?, ?, 1)""",
        (profile, goal_type, target_value, str(start_date), str(target_date)),
    )
    conn.commit()
    conn.close()


def get_goals(profile):
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM goals WHERE profile = ? AND active = 1", conn, params=(profile,)
    )
    conn.close()
    return df

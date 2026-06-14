# 💊 HealthWise — Medication & Wellness Tracker

An AI-powered personal health assistant that helps users track medications,
monitor fitness and wellness metrics, set health goals, look up reliable
medical information, and get general health guidance from an AI assistant —
with a focus on Indian dietary recommendations and family/caregiver tracking.

> **Project Track:** A2 — Medication & Wellness Tracker (Track A: Essential)
> **Tech Stack:** Python, Streamlit, SQLite, Pandas, MedlinePlus API, OpenAI API (optional)

---

## ✨ Features

- **💊 Medication Tracker** — add medications with dosage, frequency, and
  reminder times; mark doses as taken/skipped; view adherence history and charts.
- **⚠️ Medication Interaction Checker** — basic local interaction-warning system.
- **🏃 Wellness Tracker** — log steps, water intake, sleep, weight, heart rate,
  mood, and calories; import data from CSV/JSON exports.
- **📊 Health Insights** — automated, personalized insights based on your data;
  goal setting (steps, water, sleep, weight) with progress bars.
- **🍛 Indian Diet Recommendations** — diet tips for diabetes, hypertension,
  weight management, and general wellness, tailored to Indian eating patterns.
- **👨‍👩‍👧 Family Overview** — caregiver dashboard to monitor multiple profiles
  (e.g., parents, children, elderly relatives) at once.
- **🔎 Health Info Lookup** — search reliable health topics via the free
  **MedlinePlus** API (no key required).
- **🤖 AI Health Assistant** — chat-based assistant for general health
  questions (works with or without an OpenAI API key).
- **📄 Data Export** — download wellness and medication history as CSV.
- Clean, modern **Streamlit UI** with custom styling, dashboards, and badges.

> ⚠️ **Medical Disclaimer**: HealthWise is for informational and personal
> tracking purposes only. It is **not** a substitute for professional medical
> advice, diagnosis, or treatment. Always consult a qualified healthcare provider.

---

## 📁 Project Structure

```
healthwise/
├── app.py                      # Main Streamlit entry point
├── database.py                 # SQLite database setup & CRUD functions
├── requirements.txt            # Python dependencies
├── .gitignore
├── .streamlit/
│   └── config.toml             # Theme configuration
├── data/
│   └── .gitkeep                # SQLite DB created here at runtime
├── pages_modules/
│   ├── dashboard.py             # Home dashboard
│   ├── medications.py           # Medication management
│   ├── wellness.py               # Wellness/fitness tracking
│   ├── insights.py                # Insights, goals, diet tips, export
│   ├── family.py                   # Family/caregiver overview
│   ├── lookup.py                    # MedlinePlus health info search
│   └── chatbot.py                    # AI health assistant chat
└── utils/
    ├── styling.py                # Custom CSS & UI helpers
    ├── medical_data.py           # Local interaction/diet datasets
    └── ai_assistant.py           # LLM integration + fallback responder
```

---

## 🖥️ Part 1: Run the Project Locally (Step by Step)

### Step 1 — Install Python
Make sure you have **Python 3.10+** installed. Check with:
```bash
python --version
```

### Step 2 — Download/Clone this project
If you received this as a folder, just open a terminal inside the `healthwise/`
folder. (See Part 2 below for cloning from GitHub.)

### Step 3 — Create a virtual environment (recommended)
```bash
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

### Step 4 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 5 — Run the app
```bash
streamlit run app.py
```

Your browser should open automatically at `http://localhost:8501`. If not,
copy that URL into your browser.

### Step 6 (Optional) — Add an OpenAI API key for the AI Assistant
The AI Health Assistant works **without** any API key (using built-in smart
responses). To enable full conversational AI:

1. Get a key from https://platform.openai.com/api-keys
2. In the app, go to **🤖 AI Health Assistant → ⚙️ AI Settings** and paste your key.

   OR set it as an environment variable before running:
   ```bash
   # Mac/Linux
   export OPENAI_API_KEY="your-key-here"

   # Windows (PowerShell)
   $env:OPENAI_API_KEY="your-key-here"
   ```

---

## 🐙 Part 2: Push This Project to GitHub (Step by Step)

Since you'll be using **GitHub in your browser**, here's the easiest way using
**GitHub's web upload feature** (no command line needed):

### Option A — Upload via GitHub Website (Easiest)

1. **Create a new repository**
   - Go to https://github.com and log in.
   - Click the **+** icon (top right) → **New repository**.
   - Name it: `healthwise-medication-tracker` (or any name you like).
   - Choose **Public** (so reviewers can access it).
   - Do **NOT** check "Add a README" (we already have one).
   - Click **Create repository**.

2. **Upload your project files**
   - On the new repo's page, click **"uploading an existing file"** (a link
     shown on the empty repo page).
   - Drag and drop **all files and folders** from the `healthwise/` project
     folder into the upload area. (You can select multiple files/folders at once.)
   - **Important:** Make sure to upload the folder structure correctly:
     - `app.py`, `database.py`, `requirements.txt`, `.gitignore`, `README.md`
     - The `pages_modules/` folder with all its `.py` files
     - The `utils/` folder with all its `.py` files
     - The `.streamlit/` folder with `config.toml`
     - The `data/` folder with `.gitkeep`
   - Scroll down, add a commit message like "Initial commit — HealthWise app",
     and click **Commit changes**.

3. **Verify**
   - Refresh the repo page — you should see all your files and folders listed.
   - Your repo URL will look like:
     `https://github.com/YOUR_USERNAME/healthwise-medication-tracker`
   - This is the link you'll submit for evaluation. ✅

### Option B — Using Git Command Line (if you prefer)

```bash
cd healthwise
git init
git add .
git commit -m "Initial commit — HealthWise medication & wellness tracker"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/healthwise-medication-tracker.git
git push -u origin main
```

---

## ☁️ Part 3: Deploy to Streamlit Cloud (Live Demo Link)

Your submission also benefits from a **live, working URL**. Streamlit Cloud
is free and connects directly to your GitHub repo.

1. Go to https://share.streamlit.io and sign in with your **GitHub account**.
2. Click **"New app"**.
3. Select:
   - **Repository**: `YOUR_USERNAME/healthwise-medication-tracker`
   - **Branch**: `main`
   - **Main file path**: `app.py`
4. (Optional) Click **"Advanced settings"** → **Secrets** and add:
   ```toml
   OPENAI_API_KEY = "your-key-here"
   ```
   This lets the AI Assistant work with full AI responses for everyone using
   your deployed app. (Skip this if you don't have a key — the app still works.)
5. Click **Deploy**. Wait 1-2 minutes for the build to finish.
6. You'll get a live URL like:
   `https://your-app-name.streamlit.app`

Add this live URL to your GitHub repo's description and to your submission.

---

## 🎥 Part 4: Recording Your Demo Video

For your submission, record a **5-10 minute demo** showing:
1. Dashboard overview and today's medication schedule
2. Adding a medication and marking it as taken
3. Logging wellness data (steps, sleep, water) and viewing trend charts
4. Health Insights tab — personalized insights and Indian diet tips
5. Setting a wellness goal and seeing progress
6. Family Overview (add a second profile to demonstrate)
7. Health Info Lookup (search a topic like "diabetes")
8. AI Health Assistant — ask a sample question

Free screen recording tools: **OBS Studio**, **Loom**, or built-in
Windows/Mac screen recorders.

---

## 🧩 How This Maps to the Project Checklist

| Checklist Item | Implementation |
|---|---|
| GitHub repo with healthcare project structure | ✅ This repo |
| Python, pandas, LangChain-style modular structure, Streamlit | ✅ `app.py`, `database.py`, `pages_modules/` |
| Health data chatbot + medication reminders | ✅ AI Assistant + Dashboard schedule |
| Health data parsing & storage | ✅ SQLite (`database.py`) |
| Medication scheduling and alerts | ✅ Medications tab + Dashboard |
| SQLite health metrics database | ✅ `data/healthwise.db` |
| Deploy on Streamlit Cloud | ✅ See Part 3 |
| 2+ health tools integrated | ✅ Medication tracking + Wellness tracking + Insights |
| Medication interaction checking | ✅ `utils/medical_data.py` |
| Health report generation | ✅ Export tab (CSV) |
| Multiple data formats (JSON, CSV, XML) | ✅ CSV, JSON, and XML import in Wellness Tracker |
| Health goal setting & progress tracking | ✅ Insights → Set Goals |
| Family health monitoring | ✅ Family Overview tab |
| Comprehensive medication adherence monitoring | ✅ Adherence History tab |
| Health insights & recommendations | ✅ Insights tab + Indian diet tips |
| Reliable medical info source (MedlinePlus) | ✅ Lookup tab |
| Input validation & error handling | ✅ Forms validate required fields |
| README with setup instructions | ✅ This file |

---

## ⚖️ Ethics & Privacy Notes

- No real patient data should be entered during development/testing — use
  sample/dummy data.
- All health information displayed includes disclaimers that it is for
  informational purposes only.
- The SQLite database is stored locally and excluded from git via `.gitignore`.
- For a production deployment, add proper authentication, encryption at rest,
  and a data-deletion option before storing any real personal health data.

---

## 🙋 FAQ / Troubleshooting

**The AI Assistant gives generic answers.**
That's expected without an API key — it uses built-in smart responses. Add an
OpenAI key in AI Settings for full conversational AI.

**MedlinePlus search isn't returning results.**
Some sandboxed environments block outbound network calls. It will work
normally once deployed on Streamlit Cloud.

**My data disappeared after redeploying.**
Streamlit Cloud's filesystem can reset on redeploy. SQLite is great for local
demos; for persistent production data consider PostgreSQL (Track B stack).

---

## 📜 License
This project was built for educational purposes as part of a healthcare
monitoring AI agent development course.

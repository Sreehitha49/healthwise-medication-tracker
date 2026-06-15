

import streamlit as st


def inject_custom_css():
    st.markdown(
        """
        <style>
        /* ---------- Global ---------- */
        html, body, [class*="css"] {
            font-family: 'Segoe UI', 'Inter', sans-serif;
        }

        /* App background: soft gradient + subtle dot pattern */
        .stApp {
            background:
                radial-gradient(circle at 1px 1px, rgba(14,148,148,0.07) 1px, transparent 1px),
                linear-gradient(135deg, #eafaf8 0%, #f6fbfa 35%, #ffffff 70%, #eef6ff 100%);
            background-size: 22px 22px, 100% 100%;
            background-attachment: fixed;
        }

        .main {
            background: transparent;
        }

        .block-container {
            padding-top: 2rem;
        }

        /* ---------- Sidebar ---------- */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #ffffff 0%, #f0fbfa 100%);
            border-right: 1px solid #e3f3f1;
        }

        /* ---------- Sidebar branding ---------- */
        .sidebar-brand {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 6px 0 0 0;
        }
        .brand-icon {
            font-size: 2.2rem;
            background: linear-gradient(135deg, #0E9594, #36c2c0);
            -webkit-background-clip: text;
            background-clip: text;
        }
        .brand-text {
            font-size: 1.7rem;
            font-weight: 800;
            background: linear-gradient(135deg, #0E9594, #2563eb);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            letter-spacing: -0.5px;
        }
        .brand-tagline {
            font-size: 0.8rem;
            color: #6b7280;
            margin-top: -4px;
            margin-bottom: 0.5rem;
        }

        /* ---------- Disclaimer box ---------- */
        .disclaimer-box {
            background-color: #FFF4E5;
            border: 1px solid #FFD8A8;
            border-radius: 10px;
            padding: 10px 12px;
            font-size: 0.75rem;
            color: #7c4a03;
            line-height: 1.4;
        }

        /* ---------- Page header ---------- */
        .page-title {
            font-size: 2.2rem;
            font-weight: 800;
            background: linear-gradient(135deg, #0E9594, #2563eb);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.1rem;
            display: inline-block;
        }
        .page-subtitle {
            color: #6b7280;
            font-size: 1rem;
            margin-bottom: 1.4rem;
        }

        /* ---------- Metric / stat cards ---------- */
        .stat-card {
            background: linear-gradient(145deg, #ffffff 0%, #f6fdfc 100%);
            border-radius: 16px;
            padding: 1.1rem 1.3rem;
            box-shadow: 0 4px 14px rgba(14, 148, 148, 0.08);
            border: 1px solid #e3f3f1;
            height: 100%;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .stat-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 22px rgba(14, 148, 148, 0.14);
        }
        .stat-card .stat-label {
            font-size: 0.8rem;
            color: #6b7280;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .stat-card .stat-value {
            font-size: 1.9rem;
            font-weight: 800;
            color: #111827;
            margin-top: 0.2rem;
        }
        .stat-card .stat-delta {
            font-size: 0.8rem;
            margin-top: 0.3rem;
            font-weight: 600;
        }
        .stat-delta.positive { color: #16a34a; }
        .stat-delta.negative { color: #dc2626; }
        .stat-delta.neutral { color: #6b7280; }

        /* ---------- Pill badges ---------- */
        .badge {
            display: inline-block;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 700;
        }
        .badge-success { background: #DCFCE7; color: #166534; }
        .badge-warning { background: #FEF3C7; color: #92400E; }
        .badge-danger  { background: #FEE2E2; color: #991B1B; }
        .badge-info    { background: #DBEAFE; color: #1E40AF; }

        /* ---------- Medication card ---------- */
        .med-card {
            background: linear-gradient(145deg, #ffffff 0%, #f9fefe 100%);
            border-radius: 14px;
            padding: 1rem 1.2rem;
            border: 1px solid #e3f3f1;
            margin-bottom: 0.7rem;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
            transition: box-shadow 0.15s ease;
        }
        .med-card:hover {
            box-shadow: 0 6px 18px rgba(14, 148, 148, 0.12);
        }
        .med-name {
            font-size: 1.05rem;
            font-weight: 700;
            color: #111827;
        }
        .med-meta {
            font-size: 0.85rem;
            color: #6b7280;
        }

        /* ---------- Buttons ---------- */
        .stButton>button {
            border-radius: 10px;
            font-weight: 600;
            border: 1px solid #d1f0ee;
            transition: all 0.15s ease;
        }
        .stButton>button:hover {
            border-color: #0E9594;
            color: #0E9594;
            box-shadow: 0 2px 8px rgba(14, 148, 148, 0.15);
        }

        /* Primary action buttons (form submit) get a gradient */
        .stButton>button[kind="primaryFormSubmit"],
        button[kind="primary"] {
            background: linear-gradient(135deg, #0E9594, #2563eb);
            color: white !important;
            border: none;
        }
        .stButton>button[kind="primaryFormSubmit"]:hover,
        button[kind="primary"]:hover {
            opacity: 0.9;
            color: white !important;
        }

        /* ---------- Section divider ---------- */
        .section-header {
            font-size: 1.25rem;
            font-weight: 750;
            color: #111827;
            margin-top: 1.2rem;
            margin-bottom: 0.5rem;
            border-left: 4px solid #0E9594;
            padding-left: 10px;
            background: linear-gradient(90deg, rgba(14,148,148,0.06), transparent);
            border-radius: 0 8px 8px 0;
            padding-top: 4px;
            padding-bottom: 4px;
        }

        /* ---------- Chat bubbles ---------- */
        .chat-bubble-user {
            background: #0E9594;
            color: white;
            padding: 10px 14px;
            border-radius: 14px 14px 2px 14px;
            margin: 6px 0;
            max-width: 80%;
            margin-left: auto;
        }
        .chat-bubble-bot {
            background: #f1f5f9;
            color: #111827;
            padding: 10px 14px;
            border-radius: 14px 14px 14px 2px;
            margin: 6px 0;
            max-width: 80%;
        }

        /* hide default streamlit footer/menu for cleaner demo */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def stat_card(label, value, delta=None, delta_type="neutral", icon=""):
    delta_html = ""
    if delta is not None:
        delta_html = f'<div class="stat-delta {delta_type}">{delta}</div>'
    return f"""
    <div class="stat-card">
        <div class="stat-label">{icon} {label}</div>
        <div class="stat-value">{value}</div>
        {delta_html}
    </div>
    """


def badge(text, kind="info"):
    return f'<span class="badge badge-{kind}">{text}</span>'

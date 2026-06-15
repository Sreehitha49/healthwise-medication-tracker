"""
utils/ai_assistant.py
Wraps calls to an LLM (OpenAI-compatible API) for the AI Health Assistant.
Falls back to a rule-based responder if no API key is configured,
so the app remains fully functional and demo-able without API keys.
"""

import os
import streamlit as st

SYSTEM_PROMPT = """You are HealthWise Assistant, a friendly AI health information helper
embedded in a personal medication and wellness tracking app.

Rules you MUST follow:
- You are NOT a doctor. Always include a brief reminder that you provide general
  information only and the user should consult a qualified healthcare professional
  for diagnosis, treatment, or medication changes.
- Do not diagnose conditions. You may explain general information about symptoms,
  medications, nutrition, and wellness in plain language.
- If the user describes an emergency (e.g., chest pain, difficulty breathing,
  signs of stroke, severe bleeding, suicidal thoughts), tell them to seek
  immediate emergency medical care (call local emergency services) rather than
  continuing the conversation casually.
- Keep responses concise, supportive, and easy to understand.
- When relevant, suggest the user log information in the Medications or Wellness
  Tracker sections of this app.
"""


def _get_api_key():
    return os.environ.get("OPENAI_API_KEY") or st.session_state.get("openai_api_key", "")


def is_ai_configured():
    return bool(_get_api_key())


def ask_health_assistant(user_message, history=None):
    """
    Sends the user's message to an LLM if configured; otherwise returns
    a helpful rule-based fallback response.
    """
    api_key = _get_api_key()

    if not api_key:
        return _fallback_response(user_message)

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        if history:
            messages.extend(history[-10:])
        messages.append({"role": "user", "content": user_message})

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=0.4,
            max_tokens=400,
        )
        return response.choices[0].message.content
    except Exception as e:
        return (
            "⚠️ I couldn't reach the AI service right now "
            f"({e}). Here's a general response instead:\n\n"
            + _fallback_response(user_message)
        )


def _fallback_response(user_message):
    """Simple keyword-based fallback so the app works without an API key."""
    msg = user_message.lower()

    emergency_keywords = [
        "chest pain", "can't breathe", "cannot breathe", "suicidal",
        "severe bleeding", "unconscious", "stroke", "heart attack"
    ]
    if any(k in msg for k in emergency_keywords):
        return (
            "🚨 This sounds like it could be a medical emergency. "
            "Please call your local emergency number or go to the nearest "
            "emergency room immediately. I'm not able to help with emergencies."
        )

    if "medication" in msg or "medicine" in msg or "dose" in msg:
        return (
            "I can help you track medications in the **Medications** tab — "
            "you can add dosage, frequency, and reminder times there. "
            "For questions about whether a medication is right for you, dosage "
            "changes, or interactions, please check with your doctor or pharmacist.\n\n"
            "_This is general information only, not medical advice._"
        )

    if "diet" in msg or "food" in msg or "nutrition" in msg or "eat" in msg:
        return (
            "Great question! Check the **Health Insights** tab for personalized "
            "Indian dietary tips based on common goals (diabetes-friendly, "
            "blood-pressure friendly, weight management, or general wellness). "
            "Eating a balance of whole grains, dals, vegetables, and fruits, "
            "while limiting fried and sugary foods, is generally a good place to start.\n\n"
            "_This is general information only, not medical advice._"
        )

    if "sleep" in msg:
        return (
            "Good sleep (around 7–8 hours for most adults) supports recovery, "
            "mood, and metabolism. Try keeping a consistent bedtime, limiting "
            "screens before bed, and avoiding caffeine late in the day. "
            "Log your sleep hours in the **Wellness Tracker** to see your trends.\n\n"
            "_This is general information only, not medical advice._"
        )

    if "step" in msg or "exercise" in msg or "walk" in msg or "workout" in msg:
        return (
            "A common general target is around 7,000–10,000 steps per day, "
            "but any increase in activity is beneficial. You can log your "
            "daily steps in the **Wellness Tracker** and track your progress "
            "toward goals in **Health Insights**.\n\n"
            "_This is general information only, not medical advice._"
        )

    return (
        "I'm your HealthWise assistant! I can help explain general health "
        "topics, point you to the right part of the app (Medications, "
        "Wellness Tracker, Health Insights), or answer general wellness "
        "questions.\n\n"
        "💡 *Tip: For more detailed AI responses, add your OpenAI API key in "
        "the AI Assistant page settings.*\n\n"
        "_Remember: I provide general information only, not medical advice. "
        "Please consult a healthcare professional for personal medical concerns._"
    )

"""
pages_modules/chatbot.py
AI Health Assistant chat interface.
"""

import streamlit as st
from utils.ai_assistant import ask_health_assistant, is_ai_configured


def render():
    st.markdown('<div class="page-title">🤖 AI Health Assistant</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">Ask general health, wellness, or medication-tracking questions</div>',
        unsafe_allow_html=True,
    )

    with st.expander("⚙️ AI Settings (optional)"):
        st.caption(
            "Add an OpenAI API key for richer, conversational responses. "
            "Without a key, the assistant uses helpful built-in responses."
        )
        api_key = st.text_input("OpenAI API Key", type="password",
                                 value=st.session_state.get("openai_api_key", ""))
        if st.button("Save key for this session"):
            st.session_state["openai_api_key"] = api_key
            st.success("Saved for this session.")

    if is_ai_configured():
        st.success("✅ AI assistant is using your configured API key.")
    else:
        st.info("ℹ️ Using built-in responses (no API key configured). Add a key above for full AI chat.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-bubble-user">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-bubble-bot">{msg["content"]}</div>', unsafe_allow_html=True)

    # Suggested questions
    if not st.session_state.chat_history:
        st.markdown("**Try asking:**")
        suggestions = [
            "What should I eat for better blood sugar control?",
            "How much sleep do I need?",
            "Why is medication adherence important?",
            "How many steps should I aim for daily?",
        ]
        cols = st.columns(2)
        for i, s in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(s, key=f"sugg_{i}", use_container_width=True):
                    st.session_state.chat_history.append({"role": "user", "content": s})
                    response = ask_health_assistant(s, st.session_state.chat_history)
                    st.session_state.chat_history.append({"role": "assistant", "content": response})
                    st.rerun()

    user_input = st.chat_input("Type your health question here...")
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.spinner("Thinking..."):
            response = ask_health_assistant(user_input, st.session_state.chat_history)
        st.session_state.chat_history.append({"role": "assistant", "content": response})
        st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear conversation"):
            st.session_state.chat_history = []
            st.rerun()

    st.markdown("---")
    st.caption(
        "⚠️ **Medical Disclaimer**: This AI assistant provides general health "
        "information only. It is not a doctor and cannot diagnose conditions "
        "or prescribe treatment. In an emergency, contact local emergency "
        "services immediately."
    )

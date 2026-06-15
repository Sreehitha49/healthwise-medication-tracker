"""
pages_modules/lookup.py
Medical/health information lookup using MedlinePlus (free, no API key needed).
"""

import streamlit as st
import requests
import xml.etree.ElementTree as ET


MEDLINEPLUS_URL = "https://wsearch.nlm.nih.gov/ws/query"


def search_medlineplus(query, max_results=5):
    """Query the free MedlinePlus Connect / Web Service API (no key required)."""
    params = {
        "db": "healthTopics",
        "term": query,
        "retmax": max_results,
    }
    try:
        resp = requests.get(MEDLINEPLUS_URL, params=params, timeout=8)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)

        results = []
        for doc in root.findall(".//document"):
            title, url, snippet = None, doc.get("url"), None
            for content in doc.findall("content"):
                name = content.get("name")
                text = "".join(content.itertext()).strip()
                if name == "title":
                    title = text
                elif name == "FullSummary" and not snippet:
                    snippet = text

            if title:
                results.append({
                    "title": title,
                    "url": url,
                    "snippet": (snippet[:400] + "...") if snippet and len(snippet) > 400 else snippet,
                })
        return results
    except Exception as e:
        return {"error": str(e)}


def render():
    st.markdown('<div class="page-title">🔎 Health Information Lookup</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">Search reliable health topics powered by MedlinePlus (NIH)</div>',
        unsafe_allow_html=True,
    )

    st.info(
        "ℹ️ Results come from **MedlinePlus**, a free service from the U.S. National Library "
        "of Medicine. This information is educational only and not a substitute for "
        "professional medical advice."
    )

    query = st.text_input("Search a health topic, condition, or medication", placeholder="e.g., diabetes, ibuprofen, hypertension")

    common_topics = ["Diabetes", "Hypertension", "Asthma", "Anemia", "Vitamin D deficiency", "Cholesterol"]
    st.markdown("**Quick topics:**")
    cols = st.columns(len(common_topics))
    for i, topic in enumerate(common_topics):
        with cols[i]:
            if st.button(topic, key=f"topic_{topic}", use_container_width=True):
                query = topic

    if query:
        with st.spinner(f"Searching for '{query}'..."):
            results = search_medlineplus(query)

        if isinstance(results, dict) and "error" in results:
            st.error(f"Couldn't reach MedlinePlus right now: {results['error']}")
            st.caption("Tip: this may be a network restriction in this environment. "
                       "When deployed to Streamlit Cloud, this should work normally.")
        elif not results:
            st.warning("No results found. Try a different search term.")
        else:
            st.markdown(f"#### Results for \"{query}\"")
            for r in results:
                with st.container():
                    st.markdown(f"**[{r['title']}]({r['url']})**")
                    if r["snippet"]:
                        st.write(r["snippet"])
                    st.caption(f"Source: MedlinePlus — {r['url']}")
                    st.markdown("---")

    st.caption(
        "⚠️ **Reminder**: Always verify health information with a licensed healthcare "
        "professional. This tool is for general educational purposes only."
    )

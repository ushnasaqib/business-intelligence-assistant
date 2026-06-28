"""
app.py - Streamlit UI for BI Assistant
"""

import streamlit as st
from dotenv import load_dotenv
from crew import run_bi_crew

load_dotenv()

st.set_page_config(
    page_title="BI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Business Intelligence Assistant")
st.caption("Powered by CrewAI · 4 Agents · LangFuse Observability · Fallback-Resilient")

with st.sidebar:
    st.header("🧠 System Info")
    st.markdown("""
    **Agents:**
    1. Research Agent
    2. Analysis Agent  
    3. Writer Agent
    4. Reviewer Agent
    
    **Tools:**
    - 🔍 Web Search (Tavily)
    - 📰 News Fetch (NewsAPI)
    - 📝 Text Summarizer (Custom)
    
    **Fallbacks:**
    - Tavily → DuckDuckGo
    - NewsAPI → Tavily News
    - GPT-4o-mini → GPT-3.5
    - Output validation
    """)
    st.divider()
    st.caption("View traces at [cloud.langfuse.com](https://cloud.langfuse.com)")

st.subheader("Enter a Company or Topic")

examples = ["Tesla Inc", "OpenAI", "Netflix", "Saudi Aramco", "Global AI Chip Market"]
cols = st.columns(len(examples))
for i, ex in enumerate(examples):
    if cols[i].button(ex):
        st.session_state["topic"] = ex

topic = st.text_input(
    "Company or Topic",
    value=st.session_state.get("topic", ""),
    placeholder="e.g. Tesla Inc, OpenAI, Electric Vehicle Industry..."
)

if st.button("🚀 Generate BI Report", type="primary", use_container_width=True):
    if not topic.strip():
        st.warning("Please enter a company name or topic.")
    else:
        with st.spinner(f"Running 4 agents on '{topic}'... this takes 1-2 minutes..."):
            result = run_bi_crew(topic)

        report     = result.get("report", "No report generated.")
        validation = result.get("validation", {})
        score      = validation.get("score", 0)
        valid      = validation.get("valid", False)
        issues     = validation.get("issues", [])

        if valid:
            st.success(f"✅ Report approved! Quality score: {score}/100")
        else:
            st.warning(f"⚠️ Quality score: {score}/100 — {', '.join(issues)}")

        tab1, tab2 = st.tabs(["📄 BI Report", "ℹ️ Metadata"])

        with tab1:
            st.markdown(report)
            st.download_button(
                "⬇️ Download Report",
                data=report,
                file_name=f"bi_report_{topic.replace(' ', '_')}.md",
                mime="text/markdown"
            )

        with tab2:
            st.markdown(f"""
            **Topic:** {topic}  
            **Quality Score:** {score}/100  
            **Status:** {'✅ Approved' if valid else '⚠️ Review Recommended'}  
            **Agents:** Research → Analysis → Writer → Reviewer  
            **Tools:** Web Search, News Fetch, Text Summarizer  
            **Observability:** Langfuse (cloud.langfuse.com)
            """)
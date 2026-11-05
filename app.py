from html import escape
import logging

import streamlit as st

from pipeline import research_steps

st.set_page_config(page_title="ResearchMind", layout="wide")
st.markdown("""
<style>
.stApp { background: #141415; color: #ededed; }
.block-container { max-width: 1280px; padding: 80px 32px 48px; }
[data-testid="stHeadingWithActionElements"] h1 { font-family: Georgia, serif; font-size: 48px !important; font-weight: 400 !important; }
h2, h3 { font-weight: 500 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: #a1a1a6 !important; }
[data-testid="stTextInput"] input { background: #232325; color: #ededed; }
[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] { border-radius: 12px; }
.stButton button[kind="primary"] { background: #e9b872; color: #141415; border: 0; }
.stButton button[kind="primary"] p { color: #141415; }
.stButton button[kind="primary"]:hover { background: #f0c68d; color: #141415; }
button:focus-visible, input:focus-visible { outline: 2px solid #e9b872 !important; outline-offset: 4px; }
.step { display: grid; grid-template-columns: 32px 1fr auto; gap: 12px;
        align-items: baseline; padding: 20px 0; border-bottom: 1px solid #343437; }
.step-number, .step-state { font: 13px monospace; font-variant-numeric: tabular-nums; color: #a1a1a6; }
.step-title { font-size: 16px; font-weight: 500; }
.step-desc { grid-column: 2 / -1; color: #a1a1a6; font-size: 14px; }
.step.running .step-number, .step.running .step-state { color: #e9b872; }
.step.failed .step-state { color: #ff9898; }
.worknote { border-left: 2px solid #e9b872; padding-left: 16px; margin: 24px 0; color: #a1a1a6; }
@media (max-width: 640px) {
  .block-container { padding: 80px 16px 32px; }
  [data-testid="stHeadingWithActionElements"] h1 { font-size: 36px !important; }
}
</style>
""", unsafe_allow_html=True)

STAGES = [
    ("search_results", "Search", "Find web sources for your topic"),
    ("scraped_content", "Read", "Read the most relevant source in depth"),
    ("report", "Write", "Turn the evidence into a structured report"),
    ("feedback", "Review", "Assess the report's structure and clarity"),
]
if "results" not in st.session_state:
    st.session_state.results = {}
    st.session_state.error = ""
    st.session_state.failed_stage = ""
    st.session_state.research_topic = ""

st.caption("ResearchMind / Research workspace")
st.title("From a question to a sourced report")
st.write("Search the web, read a source in depth, and draft a report you can check.")
st.divider()

left, right = st.columns([5, 4], gap="large")
with left:
    st.subheader("Start an investigation")
    with st.container(border=True):
        topic = st.text_input("Research topic", placeholder="e.g. How do retrieval-augmented language models work?")
        run = st.button("Research topic", type="primary", use_container_width=True)
    st.caption("Example topics: LLM agents · CRISPR gene editing · Fusion energy")
    st.markdown('<div class="worknote">Keep the evidence close<br>Read the source extracts alongside the draft before using its claims.</div>', unsafe_allow_html=True)

with right:
    st.subheader("Research stages")
    stages_panel = st.empty()


def render_stages(active=""):
    rows = []
    for number, (key, title, description) in enumerate(STAGES, 1):
        state = ("done" if key in st.session_state.results else
                 "failed" if key == st.session_state.failed_stage else
                 "running" if key == active else "waiting")
        rows.append(
            f'<div class="step {state}"><span class="step-number">{number:02d}</span>'
            f'<span class="step-title">{escape(title)}</span>'
            f'<span class="step-state">{state.capitalize()}</span>'
            f'<span class="step-desc">{escape(description)}</span></div>'
        )
    stages_panel.markdown("".join(rows), unsafe_allow_html=True)


render_stages()
if run:
    if not topic.strip():
        st.warning("Enter a research topic")
    else:
        st.session_state.results = {}
        st.session_state.error = ""
        st.session_state.failed_stage = ""
        st.session_state.research_topic = topic.strip()
        active = STAGES[0][0]
        render_stages(active)
        try:
            with st.spinner("Research in progress"):
                for index, (key, output) in enumerate(research_steps(topic)):
                    st.session_state.results[key] = output
                    active = STAGES[index + 1][0] if index + 1 < len(STAGES) else ""
                    render_stages(active)
        except Exception:
            logging.getLogger(__name__).exception("Research stage failed: %s", active)
            st.session_state.failed_stage = active
            st.session_state.error = "Research stopped. Check your API configuration or try again. Completed stages are saved below."
        render_stages()

if st.session_state.error:
    st.error(st.session_state.error)

results = st.session_state.results
if results:
    st.divider()
    st.subheader("Research notebook")
    st.caption(st.session_state.research_topic)
    if "search_results" in results:
        with st.expander("Search results"):
            st.text(results["search_results"])
    if "scraped_content" in results:
        with st.expander("Source extract"):
            st.text(results["scraped_content"])
    if "report" in results:
        st.subheader("Research report")
        st.markdown(results["report"])
        st.download_button("Download report (.md)", results["report"], "research-report.md", "text/markdown")
    if "feedback" in results:
        st.subheader("Review notes")
        st.caption("The model's review score measures its opinion of the draft, not verified factual accuracy.")
        st.markdown(results["feedback"])

st.divider()
st.caption("ResearchMind · Search → Read → Write → Review")

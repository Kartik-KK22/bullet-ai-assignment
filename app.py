import streamlit as st
import json
import os
from dotenv import load_dotenv
from analyzer import AIAnalyzer

# Load environment variables from .env if it exists
load_dotenv()

# Page Configuration
st.set_page_config(page_title="Script Insight AI", page_icon="🎬", layout="wide")

# App header
st.title("🎬 Script Insight AI")
st.markdown("""
Analyze your short scripts for storytelling quality, emotional arcs, and engagement potential.
""")

# Determine provider from environment
azure_key = os.environ.get("AZURE_OPENAI_API_KEY")
gemini_key = os.environ.get("GEMINI_API_KEY")

if azure_key:
    provider_key = "azure"
    provider_display = "Azure OpenAI"
elif gemini_key:
    provider_key = "gemini"
    provider_display = "Gemini"
else:
    provider_key = None
    provider_display = None

# Sidebar
st.sidebar.markdown("### Model Status")
if provider_key:
    st.sidebar.success(f"Connected to **{provider_display}**")
else:
    st.sidebar.error("No API keys found in environment.")
    st.sidebar.info(
        "Please set `AZURE_OPENAI_API_KEY` or `GEMINI_API_KEY` in your environment."
    )

st.sidebar.markdown("---")
st.sidebar.markdown("Built for **Bullet – Generative AI & Content Intelligence**")

# Sample Script
SAMPLE_SCRIPT = """Title: The Last Message

Scene
Riya receives a message from her ex-boyfriend after five years.

Dialogue
Riya: Why now?
Arjun: Because today I learned the truth.
Riya: What truth?
Arjun: That the accident wasn't your fault."""

# Script Input Area
script_input = st.text_area(
    "Paste your script here (Scene description + Dialogue)",
    value=SAMPLE_SCRIPT,
    height=300,
)

if st.button("Analyze Script", type="primary"):
    if not script_input.strip():
        st.error("Please enter a script to analyze.")
    elif not provider_key:
        st.error(
            "Model provider not configured. Please check your environment variables."
        )
    else:
        with st.spinner(f"Analyzing storytelling elements using {provider_display}..."):
            # Initialize with no explicit kwargs, let it pull from ENV
            analyzer = AIAnalyzer(provider=provider_key)
            results = analyzer.analyze_script(script_input)

            if "error" in results:
                st.error(results["error"])
            else:
                # Summary and Scores
                col_score, col_summary = st.columns([1, 2])

                with col_score:
                    st.subheader("📊 Engagement Score")
                    score = results["engagement"]["overall_score"]
                    st.metric("Overall Score", f"{score}/10")

                    # Score Breakdown
                    st.markdown("**Factors:**")
                    factors = results["engagement"]["factors"]
                    for factor, explanation in factors.items():
                        st.markdown(
                            f"- **{factor.replace('_', ' ').title()}:** {explanation}"
                        )

                with col_summary:
                    st.subheader("📝 Story Summary")
                    st.write(results["summary"])

                    st.subheader("🎭 Emotional Analysis")
                    st.markdown(
                        f"**Dominant Emotions:** {', '.join(results['emotional_analysis']['dominant_emotions'])}"
                    )
                    st.info(
                        f"**Emotional Arc:** {results['emotional_analysis']['emotional_arc']}"
                    )

                st.markdown("---")

                # Suggestions and Highlights
                col_imp, col_susp = st.columns([1, 1])

                with col_imp:
                    st.subheader("💡 Suggestions for Improvement")
                    for imp in results["improvements"]:
                        with st.expander(f"{imp['category']}"):
                            st.write(imp["suggestion"])

                with col_susp:
                    if (
                        "suspenseful_moment" in results
                        and results["suspenseful_moment"]
                    ):
                        st.subheader("⚡ Suspense Highlight")
                        st.success(
                            f"**Moment:** {results['suspenseful_moment']['moment']}"
                        )
                        st.write(results["suspenseful_moment"]["reason"])

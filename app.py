"""Streamlit dashboard for farm-of-quants."""

import time

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from orchestrator import FarmOrchestrator
from fund.signal_adapter import signals_to_summary

st.set_page_config(page_title="Farm of Quants", page_icon="📊", layout="wide")
st.title("📊 Farm of Quants")

tab_signals, tab_portfolio, tab_content = st.tabs(["Signals", "Portfolio", "Content"])

with tab_signals:
    st.header("Run Analysis")
    tickers_input = st.text_input("Tickers (space-separated)", value="NVDA AAPL MSFT")
    run_btn = st.button("🚀 Analyze", type="primary")

    if run_btn and tickers_input:
        tickers = [t.strip().upper() for t in tickers_input.split() if t.strip()]
        with st.status(f"Analyzing {', '.join(tickers)}...", expanded=True) as status:
            start = time.time()
            orch = FarmOrchestrator()
            try:
                result = orch.run_full(tickers=tickers, trade_mode="simulate")
                duration = time.time() - start
                status.update(label=f"Done in {duration:.0f}s", state="complete")

                st.session_state["last_result"] = result
                st.session_state["last_tickers"] = tickers
            except Exception as e:
                status.update(label=f"Error: {e}", state="error")
            finally:
                orch.close()

    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        summary = signals_to_summary(result["analyst_signals"])
        st.markdown(summary)

with tab_portfolio:
    st.header("Portfolio")
    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        if result.get("decisions"):
            st.json(result["decisions"])
        if result.get("trades"):
            st.dataframe(result["trades"])
    else:
        st.info("Run an analysis first to see portfolio decisions.")

with tab_content:
    st.header("Generate Content")
    if "last_result" in st.session_state:
        content_type = st.selectbox(
            "Content type", ["report", "twitter", "linkedin", "newsletter"]
        )
        gen_btn = st.button("📝 Generate")

        if gen_btn:
            orch = FarmOrchestrator()
            try:
                content = orch.run_content(
                    st.session_state["last_result"]["analyst_signals"],
                    content_types=[content_type],
                )
                st.markdown(content.get(content_type, "No content generated"))
            finally:
                orch.close()
    else:
        st.info("Run an analysis first to generate content.")

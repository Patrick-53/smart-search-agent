import streamlit as st
import os
from src.navigator_engine import SmartSearchEngine
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Smart-Search-Agent", layout="wide", page_icon="🚀")

st.title("🚀 Smart-Search-Agent")
st.markdown(
    """
    A high-performance AI agent that searches the web and extracts clean data.
    Powered by **Groq (Llama 3.3)**, **DuckDuckGo**, and **Trafilatura**.
    """
)

# --- Sidebar ---
with st.sidebar:
    st.header("🔑 Configuration")
    groq_api_key = st.text_input("Groq API Key", value=os.getenv("GROQ_API_KEY", ""), type="password")
    tavily_api_key = st.text_input("Tavily API Key (Optional)", value=os.getenv("TAVILY_API_KEY", ""), type="password")
    if not groq_api_key:
        st.warning("Please provide a Groq API Key.")
        st.stop()

# --- Main App ---
task = st.text_input("What should the agent find?", placeholder="e.g. Current price of Bitcoin and its 24h change")

if st.button("🚀 Start Search"):
    if not task:
        st.error("Please enter a task.")
    else:
        engine = SmartSearchEngine(groq_api_key=groq_api_key, tavily_api_key=tavily_api_key)
        graph = engine.build_graph()
        
        initial_state = {
            "task": task,
            "search_queries": [],
            "search_results": [],
            "selected_url": "",
            "crawled_content": "",
            "history": [],
            "final_answer": ""
        }

        # Progress tracking
        with st.status("Agent is working...", expanded=True) as status:
            # Using synchronous .stream() since the engine is now sync
            for output in graph.stream(initial_state):
                for node_name, state_update in output.items():
                    status.write(f"✅ Finished Node: **{node_name}**")
                    
                    if state_update is None:
                        continue
                        
                    if "search_queries" in state_update and state_update["search_queries"]:
                        status.write(f"🔍 Query: `{state_update['search_queries'][-1]}`")
                    
                    if "selected_url" in state_update and state_update["selected_url"]:
                        status.write(f"🔗 Selected: {state_update['selected_url']}")
                    
                    if "final_answer" in state_update and state_update["final_answer"]:
                        st.divider()
                        st.subheader("🏁 Final Research Report")
                        st.markdown(state_update["final_answer"])
            
            status.update(label="Research Complete!", state="complete", expanded=False)

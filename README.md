# Smart-Search-Agent 🚀

**Smart-Search-Agent** is a high-performance, autonomous AI agent designed for precision fact-finding and deep web research. Unlike standard RAG systems that rely on search snippets, this agent "visits" the most relevant websites, extracts the full page content, and reasons across the entire text to provide accurate, cited answers.

## 🚀 The "Deep Research" Advantage
Most search agents only see what the search engine shows them (snippets). **Smart-Search-Agent** goes deeper:
1.  **3-Layer Fallback Search:** Uses **Tavily** (Primary), **DuckDuckGo**, and **Google** to ensure it never returns an empty result.
2.  **Full-Page Extraction:** Uses **Trafilatura** to download and clean the actual content of the best-ranked URL.
3.  **Contextual Reasoning:** Llama 3.3 (via Groq) analyzes both the full-page text and search snippets to synthesize a final fact-checked report.

## Features
- **Precision Targeting:** Selects the single best source to read deeply based on the user's objective.
- **High-Speed Inference:** Powered by Groq's LPU for near-instant reasoning and response.
- **Robustness:** Built-in error handling for site blocks, empty results, and extraction failures.
- **Professional Markdown Output:** Delivers structured, cited answers ready for use.

## Tech Stack
- **Orchestration:** LangGraph
- **Brain:** Groq (Llama 3.3 70B)
- **Search Engines:** Tavily API, DuckDuckGo (DDGS), Google Search
- **Data Extraction:** Trafilatura
- **UI:** Streamlit

## Setup
1. **Clone the repository:**
   ```bash
   git clone https://github.com/Patrick-53/smart-search-agent.git
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment:** Create a `.env` file with:
   ```text
   GROQ_API_KEY=your_groq_key
   TAVILY_API_KEY=your_tavily_key (Optional but recommended)
   ```
4. **Run the app:**
   ```bash
   streamlit run app.py
   ```

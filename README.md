# Agent-Navigator 🌐

**Agent-Navigator** is an autonomous browser agent that can navigate the web, interact with pages, and solve complex tasks just like a human. It uses **LangGraph** for orchestration, **Groq (Llama 3.3)** for reasoning, and **Playwright** for browser automation.

## Features
- **Semantic HTML Processing:** Compresses raw HTML into a "Simplified Accessibility Tree" to fit LLM context limits.
- **Autonomous Reasoning:** Evaluates page state and decides the next action (click, type, scroll, wait, or answer).
- **Persistent Memory:** Remembers previous steps and observations during its mission.
- **Action-Oriented Tools:** Directly interacts with real-world websites and data.

## Tech Stack
- **Orchestration:** LangGraph
- **Brain:** Groq (Llama 3.3 70B)
- **Browser Automation:** Playwright
- **UI:** Streamlit
- **HTML Parsing:** BeautifulSoup4 / Lxml

## Setup
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`.
3. Install Playwright browsers: `playwright install chromium`.
4. Configure your `.env` with your Groq API key.
5. Run the app: `streamlit run app.py`.

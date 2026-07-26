# Smart Search Agent

A LangGraph-powered research agent that plans a search query, uses a resilient multi-provider search strategy, selects a promising source, extracts the full page, and synthesizes a concise answer.

## Workflow

```mermaid
flowchart LR
    TASK[User Objective] --> PLAN[Query Planner]
    PLAN --> SEARCH[Search Cascade]
    SEARCH --> SELECT[Source Selector]
    SELECT --> CRAWL[Full-Page Extraction]
    CRAWL --> SYNTH[Answer Synthesis]
    SYNTH --> RESULT[Markdown Answer]

    SEARCH --> TAVILY[Tavily]
    SEARCH --> DDG[DuckDuckGo]
    SEARCH --> GOOGLE[Google Fallback]
```

## Features

- LangGraph state machine with five focused nodes
- Tavily-first search with DuckDuckGo and Google fallbacks
- LLM-based source selection
- Full-page text extraction with Trafilatura
- Search snippets as fallback context
- Bounded page content to control context size
- Streamlit progress display and final Markdown output

## Technology Stack

| Layer | Technology |
| --- | --- |
| Interface | Streamlit |
| Orchestration | LangGraph |
| LLM | Groq, Llama 3.3 70B |
| Search | Tavily, DuckDuckGo, Google |
| Extraction | Trafilatura |

## Quick Start

### 1. Clone and enter the project

```bash
git clone https://github.com/Patrick-53/smart-search-agent.git
cd smart-search-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

```bash
# Windows
.venv\Scripts\activate

# macOS or Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure credentials

Copy `.env.example` to `.env`:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_optional_tavily_api_key
```

`GROQ_API_KEY` is required. Tavily is optional because the agent can fall back to DuckDuckGo and Google.

### 5. Run the application

```bash
streamlit run app.py
```

## Project Structure

```text
.
├── app.py
├── src/
│   └── navigator_engine.py   # Search, selection, crawling, and synthesis
├── requirements.txt
└── .env.example
```

## Reliability Strategy

1. Use Tavily when an API key is available.
2. Fall back to DuckDuckGo if Tavily is unavailable or returns no results.
3. Fall back to Google if earlier providers return nothing.
4. Select one source for deep extraction.
5. Preserve all search snippets as backup context if page extraction fails.

## Design Decisions

- Each graph node owns one responsibility, making the workflow easier to inspect.
- Source selection happens before crawling to avoid downloading every result.
- Extracted page content is capped before LLM synthesis to control context usage.
- Search failures are handled at the provider boundary so the graph can continue.

## Current Limitations

- The agent deeply reads one selected page rather than comparing several full documents.
- Some websites block automated extraction or render content entirely with JavaScript.
- Search-provider behavior and rate limits can change.
- Answers should be independently verified for high-stakes use cases.

## Security

Keep API keys in `.env`. Do not use the crawler for private, authenticated, or access-restricted pages.

## Author

**Patrick Lim** — Applied AI Engineer
[GitHub](https://github.com/Patrick-53) · [LinkedIn](https://www.linkedin.com/in/patrick-lim-22a078321/)

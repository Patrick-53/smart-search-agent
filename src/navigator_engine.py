import os
from typing import TypedDict, List, Dict, Annotated
import operator
from duckduckgo_search import DDGS
from googlesearch import search as google_search
from tavily import TavilyClient
import trafilatura
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END

# --- State Definition ---
class AgentState(TypedDict):
    task: str
    search_queries: List[str]
    search_results: List[Dict]
    selected_url: str
    crawled_content: str
    history: Annotated[List[str], operator.add]
    final_answer: str

# --- The Engine Class ---
class SmartSearchEngine:
    def __init__(self, groq_api_key: str = None, tavily_api_key: str = None):
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=groq_api_key or os.getenv("GROQ_API_KEY"),
            temperature=0
        )
        self.tavily_api_key = tavily_api_key or os.getenv("TAVILY_API_KEY")

    def search_web(self, query: str, max_results: int = 5):
        """Fetches URLs and snippets from Tavily (Primary), then DDG/Google (Backups)."""
        results = []
        
        # 1. Try Tavily (Highly Reliable for AI)
        if self.tavily_api_key:
            try:
                print(f"📡 Trying Tavily for: {query}")
                tavily = TavilyClient(api_key=self.tavily_api_key)
                t_results = tavily.search(query=query, search_depth="basic", max_results=max_results)
                for r in t_results.get("results", []):
                    results.append({
                        "title": r.get("title"),
                        "href": r.get("url"),
                        "body": r.get("content")
                    })
                if results:
                    print(f"✅ Tavily found {len(results)} results.")
                    return results
            except Exception as e:
                print(f"⚠️ Tavily failed: {e}")

        # 2. Try DuckDuckGo
        try:
            print(f"🦆 Trying DuckDuckGo for: {query}")
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                ddgs_results = list(ddgs.text(query, max_results=max_results))
                for r in ddgs_results:
                    results.append({
                        "title": r.get("title"),
                        "href": r.get("href"),
                        "body": r.get("body")
                    })
            if results:
                print(f"✅ DuckDuckGo found {len(results)} results.")
                return results
        except Exception as e:
            print(f"⚠️ DuckDuckGo failed: {e}")

        # 3. Try Google if everything else failed
        if not results:
            try:
                print(f"🔍 Falling back to Google for: {query}")
                from googlesearch import search as google_search
                google_gen = google_search(query, num_results=max_results, advanced=True)
                for r in google_gen:
                    results.append({
                        "title": r.title,
                        "href": r.url,
                        "body": r.description
                    })
                if results:
                    print(f"✅ Google found {len(results)} results.")
            except Exception as e:
                print(f"❌ All search engines failed: {e}")

        return results

    def extract_content(self, url: str):
        """Extracts clean text/markdown from a URL."""
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                content = trafilatura.extract(downloaded, include_comments=False, include_tables=True)
                return content or "Could not extract readable text from this page."
            return "Failed to download page content."
        except Exception as e:
            return f"Extraction error: {e}"

    # --- Graph Nodes ---
    def planner_node(self, state: AgentState):
        """Generates a concise, effective search query."""
        prompt = f"""
        Objective: {state['task']}
        Task: Create a single search query (keywords only) that will yield the best results for this objective.
        Rules: Keep it simple, avoid long sentences.
        Example: 'Bitcoin price USD'
        """
        response = self.llm.invoke([SystemMessage(content="You are an expert at information retrieval."), HumanMessage(content=prompt)])
        query = response.content.strip().replace('"', '').replace("Query:", "").strip()
        return {"search_queries": [query], "history": [f"Generated search query: {query}"]}

    def search_node(self, state: AgentState):
        """Performs the search."""
        query = state["search_queries"][-1]
        print(f"🔍 Searching for: {query}")
        results = self.search_web(query)
        return {"search_results": results, "history": [f"Found {len(results)} results."]}

    def selector_node(self, state: AgentState):
        """Selects the best URL to crawl."""
        results = state.get("search_results", [])
        if not results:
            return {"selected_url": "ERROR", "final_answer": "I couldn't find any search results for your query. Please try a different topic."}

        results_str = "\n".join([f"ID:{i} | {r['title']} | {r.get('body', '')}" for i, r in enumerate(results)])
        prompt = f"""
        Task: {state['task']}
        Results:
        {results_str}
        
        Pick the ID of the best result to read. Output ONLY the number.
        """
        response = self.llm.invoke([SystemMessage(content="You are a research analyst."), HumanMessage(content=prompt)])
        try:
            import re
            match = re.search(r"(\d+)", response.content)
            idx = int(match.group(1)) if match else 0
            # Ensure idx is within bounds
            idx = min(max(0, idx), len(results) - 1)
            url = results[idx]["href"]
            return {"selected_url": url, "history": [f"Selected URL: {url}"]}
        except Exception as e:
            url = results[0]["href"]
            return {"selected_url": url, "history": [f"Fallback selection due to error: {e}"]}

    def crawler_node(self, state: AgentState):
        """Extracts text from the selected URL."""
        url = state.get("selected_url", "")
        if url == "ERROR" or not url:
            return {"crawled_content": ""}
            
        print(f"📥 Crawling: {url}")
        content = self.extract_content(url)
        # Truncate content to fit context
        return {"crawled_content": (content or "")[:10000], "history": ["Extracted content from page."]}

    def synthesizer_node(self, state: AgentState):
        """Writes the final answer using crawled content and search snippets."""
        if state.get("final_answer"): 
            return {}
            
        content = state.get("crawled_content", "")
        selected_url = state.get("selected_url", "")
        
        # Collect all snippets from search results as context fallback
        snippets = "\n".join([f"Source: {r['href']} | Snippet: {r['body']}" for r in state.get("search_results", [])])

        prompt = f"""
        Objective: {state['task']}
        
        Primary Source: {selected_url}
        Full Content from Primary Source:
        {content}
        
        Additional Context from other sources:
        {snippets}
        
        Instructions:
        1. Answer the objective using the provided data.
        2. If the 'Full Content' is missing or unhelpful, use the 'Additional Context' snippets.
        3. Be concise and use Markdown.
        """
        response = self.llm.invoke([SystemMessage(content="You are a professional research assistant."), HumanMessage(content=prompt)])
        return {"final_answer": response.content}

    def build_graph(self):
        """Constructs the LangGraph."""
        workflow = StateGraph(AgentState)
        
        workflow.add_node("planner", self.planner_node)
        workflow.add_node("searcher", self.search_node)
        workflow.add_node("selector", self.selector_node)
        workflow.add_node("crawler", self.crawler_node)
        workflow.add_node("synthesizer", self.synthesizer_node)
        
        workflow.set_entry_point("planner")
        workflow.add_edge("planner", "searcher")
        workflow.add_edge("searcher", "selector")
        workflow.add_edge("selector", "crawler")
        workflow.add_edge("crawler", "synthesizer")
        workflow.add_edge("synthesizer", END)
        
        return workflow.compile()

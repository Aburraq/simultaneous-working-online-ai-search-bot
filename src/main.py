from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict
from .web_operations import serp_search, reddit_search_api, reddit_post_retrieval
from .prompts import (
    get_reddit_analysis_messages,
    get_google_analysis_messages,
    get_bing_analysis_messages,
    get_synthesis_messages
)

import json
from concurrent.futures import ThreadPoolExecutor, TimeoutError

load_dotenv()

# ----------------------------
# LLMs: small (8B) for analyzers, big (20B) for synthesis
# ----------------------------
BIG_MODEL = "gpt-oss:20b"
SMALL_MODEL = "deepseek-r1:latest"   # your 8B model

llm_big = ChatOllama(
    model=BIG_MODEL,
    base_url="http://localhost:11500",
    temperature=0,
    num_ctx=3072,          # Larger context for synthesis
    num_predict=768,       # More room for final answer
    timeout=600,           # 10 minute timeout for synthesis
    keep_alive="15m"
)

llm_small = ChatOllama(
    model=SMALL_MODEL,
    base_url="http://localhost:11500",
    temperature=0,
    num_ctx=2048,          # Reasonable context size
    num_predict=512,       # Reasonable output length
    timeout=480,           # 8 minute timeout
    keep_alive="15m"
)

def call_llm_with_timeout(llm, messages, seconds=480):
    """Much longer timeout around llm.invoke for local LLMs."""
    with ThreadPoolExecutor(max_workers=1) as ex:
        fut = ex.submit(llm.invoke, messages)
        return fut.result(timeout=seconds)

def safe_json(obj, max_chars=4000) -> str:
    """Keep JSON strings much smaller for faster processing"""
    try:
        s = json.dumps(obj, ensure_ascii=False)
    except Exception:
        s = str(obj)
    return s[:max_chars]

# ----------------------------
# State
# ----------------------------
class State(TypedDict):
    messages: Annotated[list, add_messages]
    user_question: str | None
    google_results: str | None
    bing_results: str | None
    reddit_results: str | None
    selected_reddit_urls: list[str] | None
    reddit_post_data: list | None
    google_analysis: str | None
    bing_analysis: str | None
    reddit_analysis: str | None
    final_answer: str | None



# ----------------------------
# Search nodes
# ----------------------------
def google_search(state: State):
    user_question = state.get("user_question", "")
    print(f"🔍 Searching Google for: {user_question}")

    google_results = serp_search(user_question, engine="google")
    if not google_results or not google_results.get("organic"):
        print("⚠️ Google search failed, using fallback response")
        google_results = {
            "knowledge": {},
            "organic": [{"title": "Search unavailable", "snippet": "Google search API temporarily unavailable", "url": ""}]
        }
    return {"google_results": google_results}

def bing_search(state: State):
    user_question = state.get("user_question", "")
    print(f"🔍 Searching Bing for: {user_question}")

    bing_results = serp_search(user_question, engine="bing")
    if not bing_results or not bing_results.get("organic"):
        print("⚠️ Bing search failed, using fallback response")
        bing_results = {
            "knowledge": {},
            "organic": [{"title": "Search unavailable", "snippet": "Bing search API temporarily unavailable", "url": ""}]
        }
    return {"bing_results": bing_results}

def reddit_search(state: State):
    user_question = state.get("user_question", "")
    print(f"🔍 Searching Reddit for: {user_question}")

    reddit_results = reddit_search_api(keyword=user_question)
    if not reddit_results:
        print("⚠️ Reddit search failed, using fallback response")
        reddit_results = {
            "parsed_posts": [{"title": "Reddit search unavailable", "url": ""}],
            "total_found": 0
        }
    print(f"📊 Reddit results: {reddit_results.get('total_found', 0)} posts found")
    return {"reddit_results": reddit_results}

# ----------------------------
# Reddit URL selection & retrieval
# ----------------------------
def analyze_reddit_posts(state: State):
    user_question = state.get("user_question", "")
    reddit_results = state.get("reddit_results", {})

    if not reddit_results or not reddit_results.get("parsed_posts"):
        return {"selected_reddit_urls": []}

    parsed_posts = reddit_results.get("parsed_posts", [])
    selected_urls = []
    for post in parsed_posts[:5]:
        url = post.get("url", "")
        if url and url.startswith("http") and len(selected_urls) < 3:
            selected_urls.append(url)

    print("Selected URLs:")
    for i, url in enumerate(selected_urls, 1):
        print(f"   {i}. {url}")

    return {"selected_reddit_urls": selected_urls}

def retrieve_reddit_posts(state: State):
    print("Getting reddit post comments")
    selected_urls = state.get("selected_reddit_urls", [])
    if not selected_urls:
        return {"reddit_post_data": {"comments": [], "total_retrieved": 0}}

    print(f"Processing {len(selected_urls)} Reddit URLs")
    reddit_post_data = reddit_post_retrieval(selected_urls)
    if reddit_post_data and isinstance(reddit_post_data, dict):
        total_comments = reddit_post_data.get("total_retrieved", 0)
        print(f"Successfully got {total_comments} comments")
    else:
        print("Failed to get post data")
        reddit_post_data = {"comments": [], "total_retrieved": 0}
    print(reddit_post_data)
    return {"reddit_post_data": reddit_post_data}

# ----------------------------
# Analyzer nodes (use 8B)
# ----------------------------
def analyze_google_results(state: State):
    print("🔍 Analyzing Google search results (this may take several minutes)...")
    user_question = state.get("user_question", "")
    google_results = state.get("google_results", {})
    try:
        # keep payload small
        organic_results = google_results.get("organic", [])
        if isinstance(organic_results, list):
            organic_results = organic_results[:5]
        else:
            organic_results = []
        
        trimmed = {
            "knowledge": google_results.get("knowledge", {}),
            "organic": organic_results
        }
        messages = get_google_analysis_messages(user_question, safe_json(trimmed, 2000))
        print("⏳ Processing Google analysis with local LLM...")
        reply = call_llm_with_timeout(llm_small, messages, seconds=360)
        print("✅ Google analysis complete")
        return {"google_analysis": reply.content}
    except TimeoutError:
        print("⏱️ Google analysis timed out after 6 minutes")
        return {"google_analysis": "Google analysis timed out."}
    except Exception as e:
        print(f"❌ Google analysis failed: {e}")
        return {"google_analysis": "Google analysis unavailable due to processing error."}

def analyze_bing_results(state: State):
    print("🔍 Analyzing Bing search results (this may take several minutes)...")
    user_question = state.get("user_question", "")
    bing_results = state.get("bing_results", {})
    try:
        organic_results = bing_results.get("organic", [])
        if isinstance(organic_results, list):
            organic_results = organic_results[:5]
        else:
            organic_results = []
            
        trimmed = {
            "knowledge": bing_results.get("knowledge", {}),
            "organic": organic_results
        }
        messages = get_bing_analysis_messages(user_question, safe_json(trimmed, 2000))
        print("⏳ Processing Bing analysis with local LLM...")
        reply = call_llm_with_timeout(llm_small, messages, seconds=360)
        print("✅ Bing analysis complete")
        return {"bing_analysis": reply.content}
    except TimeoutError:
        print("⏱️ Bing analysis timed out after 6 minutes")
        return {"bing_analysis": "Bing analysis timed out."}
    except Exception as e:
        print(f"❌ Bing analysis failed: {e}")
        return {"bing_analysis": "Bing analysis unavailable due to processing error."}

def analyze_reddit_results(state: State):
    print("🔍 Analyzing Reddit search results (this may take several minutes)...")
    user_question = state.get("user_question", "")
    reddit_results = state.get("reddit_results", {})
    reddit_post_data = state.get("reddit_post_data", {}) or {}

    # Handle both old list format and new dict format
    comments_data = []
    if isinstance(reddit_post_data, dict):
        comments_data = reddit_post_data.get("comments", [])[:8]  # top 8 comments
    elif isinstance(reddit_post_data, list):
        # Legacy format support
        comments_data = reddit_post_data[:8]

    try:
        messages = get_reddit_analysis_messages(
            user_question,
            safe_json(reddit_results, 2000),
            safe_json(comments_data, 3000)
        )
        print("⏳ Processing Reddit analysis with local LLM...")
        reply = call_llm_with_timeout(llm_small, messages, seconds=420)
        print("✅ Reddit analysis complete")
        return {"reddit_analysis": reply.content}
    except TimeoutError:
        print("⏱️ Reddit analysis timed out after 7 minutes")
        return {"reddit_analysis": "Reddit analysis timed out."}
    except Exception as e:
        print(f"❌ Reddit analysis failed: {e}")
        return {"reddit_analysis": "Reddit analysis unavailable due to processing error."}

# ----------------------------
# Synthesis (use 20B)
# ----------------------------
def synthesize_analyses(state: State):
    print("🔄 Combining all results together (final step, may take several minutes)...")
    user_question = state.get("user_question", "")
    google_analysis = state.get("google_analysis", "")
    bing_analysis = state.get("bing_analysis", "")
    reddit_analysis = state.get("reddit_analysis", "")

    try:
        messages = get_synthesis_messages(
            user_question, google_analysis, bing_analysis, reddit_analysis
        )
        print("⏳ Processing final synthesis with 20B model...")
        reply = call_llm_with_timeout(llm_big, messages, seconds=480)
        final_answer = reply.content
        print("✅ Synthesis complete")
        return {"final_answer": final_answer, "messages": [{"role": "assistant", "content": final_answer}]}
    except TimeoutError:
        print("⏱️ Synthesis timed out after 8 minutes")
        fallback_answer = f"I collected information on '{user_question}', but the final synthesis timed out. Please try again."
        return {"final_answer": fallback_answer, "messages": [{"role": "assistant", "content": fallback_answer}]}
    except Exception as e:
        print(f"❌ Synthesis failed: {e}")
        fallback_answer = f"I found information about '{user_question}' from multiple sources, but encountered an error during final synthesis. Please try again."
        return {"final_answer": fallback_answer, "messages": [{"role": "assistant", "content": fallback_answer}]}

# ----------------------------
# Graph
# ----------------------------
graph_builder = StateGraph(State)

graph_builder.add_node("google_search", google_search)
graph_builder.add_node("bing_search", bing_search)
graph_builder.add_node("reddit_search", reddit_search)
graph_builder.add_node("analyze_reddit_posts", analyze_reddit_posts)
graph_builder.add_node("retrieve_reddit_posts", retrieve_reddit_posts)
graph_builder.add_node("analyze_google_results", analyze_google_results)
graph_builder.add_node("analyze_bing_results", analyze_bing_results)
graph_builder.add_node("analyze_reddit_results", analyze_reddit_results)
graph_builder.add_node("synthesize_analyses", synthesize_analyses)

graph_builder.add_edge(START, "google_search")
graph_builder.add_edge(START, "bing_search")
graph_builder.add_edge(START, "reddit_search")

# (kept your original wiring)
graph_builder.add_edge("google_search", "analyze_reddit_posts")
graph_builder.add_edge("bing_search", "analyze_reddit_posts")
graph_builder.add_edge("reddit_search", "analyze_reddit_posts")
graph_builder.add_edge("analyze_reddit_posts", "retrieve_reddit_posts")

graph_builder.add_edge("retrieve_reddit_posts", "analyze_google_results")
graph_builder.add_edge("retrieve_reddit_posts", "analyze_bing_results")
graph_builder.add_edge("retrieve_reddit_posts", "analyze_reddit_results")

graph_builder.add_edge("analyze_google_results", "synthesize_analyses")
graph_builder.add_edge("analyze_bing_results", "synthesize_analyses")
graph_builder.add_edge("analyze_reddit_results", "synthesize_analyses")

graph_builder.add_edge("synthesize_analyses", END)

graph = graph_builder.compile()

# ----------------------------
# Runner
# ----------------------------
def run_chatbot():
    print("🤖 Multi-Source Research Agent")
    print("🚀 8B for analysis, 20B for synthesis via Ollama")
    print("⏰ Note: Local LLM processing may take 10-15 minutes per query")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("💬 Ask me anything: ")
        if user_input.lower() in ["exit", "quit", "q"]:
            print("👋 Goodbye!")
            break

        if not user_input.strip():
            print("❓ Please enter a question")
            continue

        state = {
            "messages": [{"role": "user", "content": user_input}],
            "user_question": user_input,
            "google_results": None,
            "bing_results": None,
            "reddit_results": None,
            "selected_reddit_urls": None,
            "reddit_post_data": None,
            "google_analysis": None,
            "bing_analysis": None,
            "reddit_analysis": None,
            "final_answer": None,
        }

        print(f"\n🚀 Starting research for: '{user_input[:60]}...'")
        print("🔍 Phase 1: Searching Google, Bing, and Reddit...")
        print("⏳ Please be patient - this will take several minutes with local LLMs\n")

        import time
        start_time = time.time()

        try:
            final_state = graph.invoke(state)
            duration = time.time() - start_time
            minutes = duration / 60

            if final_state.get("final_answer"):
                print(f"\n🎉 Research Complete! (took {minutes:.1f} minutes)")
                print(f"\n📋 Final Answer:\n{final_state.get('final_answer')}\n")
            else:
                print("❌ Failed to generate final answer")

        except Exception as e:
            print(f"❌ Error during research: {e}")
            print("🔧 Try again or check your API configuration")

        print("=" * 80)

if __name__ == "__main__":
    run_chatbot()

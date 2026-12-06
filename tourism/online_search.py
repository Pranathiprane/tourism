"""Online travel discovery using Tavily Search API."""
import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def _api_key():
    key = os.getenv("TAVILY_API_KEY")
    if not key:
        try:
            key = st.secrets.get("TAVILY_API_KEY")
        except Exception:
            key = None
    return key


def search_travel(query: str, category: str = "All travel results", max_results: int = 8):
    """Search public web pages. Results are informational, not live availability."""
    api_key = _api_key()
    if not api_key:
        raise RuntimeError("TAVILY_API_KEY is missing. Add your Tavily API key to the project's .env file.")

    query = query.strip()
    if category == "Hotels":
        search_query = f"best hotels and accommodation in {query} hotel names addresses official websites"
    elif category == "Tourist attractions":
        search_query = f"top tourist attractions and places to visit in {query}"
    else:
        search_query = f"travel guide hotels tourist attractions things to do in {query}"

    response = requests.post(
        "https://api.tavily.com/search",
        json={
            "api_key": api_key,
            "query": search_query,
            "search_depth": "advanced",
            "topic": "general",
            "max_results": max_results,
            "include_answer": True,
            "include_images": True,
        },
        timeout=35,
    )
    if response.status_code != 200:
        raise RuntimeError(f"Online search failed ({response.status_code}): {response.text[:400]}")
    data = response.json()
    return {
        "answer": data.get("answer", ""),
        "results": data.get("results", []),
        "images": data.get("images", []),
    }

import os
from google import genai
from google.genai import types
from langchain_core.tools import tool

client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

@tool
def google_grounded_search(query: str) -> str:
    """
    Performs a Google Search using Google's Grounding technology.
    Use this to find client strategy, competitor info, or technical specs.
    Returns a synthesized answer with citations.
    """
    try:
        search_prompt = (
            f"Search the web for information about: {query}\n\n"
            "Return a comprehensive summary of the search results."
        )
        
        # Using Gemini 2.5 Flash for fast synthesis
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=search_prompt,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())],
                temperature=0.0
            )
        )
        
        summary = response.text if response.text else "No results found."
        sources_str = "\n\n--- SOURCES ---"
        sources_found = False
        
        # Extract grounding metadata (sources)
        if response.candidates and response.candidates[0].grounding_metadata:
            grounding_chunks = response.candidates[0].grounding_metadata.grounding_chunks or []
            web_chunks = [
                chunk for chunk in grounding_chunks
                if hasattr(chunk, "web") and chunk.web
            ]
            
            seen_urls = set()
            for chunk in web_chunks:
                if hasattr(chunk.web, "uri") and chunk.web.uri:
                    url = chunk.web.uri
                    if url not in seen_urls:
                        title = getattr(chunk.web, "title", None) or "Untitled"
                        sources_str += f"\n• {title}\n  URL: {url}\n"
                        seen_urls.add(url)
                        sources_found = True
        
        if not sources_found:
            sources_str += "\nNo sources were found for this query."
        
        return summary + sources_str
        
    except Exception as e:
        return f"Search Error: {str(e)}"

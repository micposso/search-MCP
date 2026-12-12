import os
from collections.abc import Mapping
from typing import Annotated

import serpapi
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import BaseModel, Field, StringConstraints

mcp = FastMCP("SerpApi Search")


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str


@mcp.tool
def web_search(
    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)],
    limit: Annotated[int, Field(ge=1, le=10)] = 5,
) -> list[SearchResult]:
    """Search Google through SerpApi and return up to limit organic results in rank order."""
    api_key = os.getenv("SERPAPI_API_KEY", "").strip()
    if not api_key:
        raise ToolError("Set SERPAPI_API_KEY in the server environment to enable search.")

    client = serpapi.Client(api_key=api_key, timeout=30)
    try:
        response = client.search(engine="google", q=query)
    except serpapi.TimeoutError:
        raise ToolError("SerpApi timed out. Try again.") from None
    except serpapi.HTTPConnectionError:
        raise ToolError("Could not connect to SerpApi.") from None
    except serpapi.HTTPError as exc:
        raise ToolError(f"SerpApi returned HTTP {exc.status_code}.") from None
    finally:
        client.session.close()

    if not isinstance(response, Mapping):
        raise ToolError("SerpApi returned an unexpected response format.")
    if response.get("error") and response.get("search_metadata", {}).get("status") != "Success":
        raise ToolError("SerpApi could not complete the search.")

    return [
        SearchResult(title=item["title"], url=item["link"], snippet=item.get("snippet") or "")
        for item in response.get("organic_results", [])
        if item.get("title") and item.get("link")
    ][:limit]


if __name__ == "__main__":
    mcp.run(transport="stdio")

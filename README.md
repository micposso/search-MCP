# MCP Search

A local FastMCP server that exposes one tool, `web_search`. It searches Google through SerpApi and returns organic results in rank order. Each result contains a title, URL, and snippet. The optional `limit` accepts 1–10 and defaults to 5.

## Setup

From the project directory, install the locked dependencies and create your local configuration.

```sh
uv sync --locked
cp -n .env.example .env
```

Set `SERPAPI_API_KEY` in `.env` to your key from the [SerpApi dashboard](https://serpapi.com/manage-api-key).

## Connect an MCP client

Add this entry to a client that supports `mcpServers`. Replace the project path with the absolute path to this directory. If your client cannot find `uv`, set `command` to the path printed by `command -v uv`.

```json
{
  "mcpServers": {
    "search": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/MCP-SEARCH", "run", "--locked", "--env-file", ".env", "python", "server.py"]
    }
  }
}
```

The client starts the server over stdio. Try asking it to use `web_search` with `{"query": "FastMCP documentation", "limit": 3}`.

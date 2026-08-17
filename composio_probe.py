#!/usr/bin/env python3
"""Optional Composio SDK/MCP proof-of-concept.

Requires:
  pip install composio
  set COMPOSIO_API_KEY=...

This does not store or print the API key. It creates a scoped session and prints
the hosted MCP endpoint metadata, following Composio's current session-MCP API.
"""
import os

def main():
    key=os.getenv("COMPOSIO_API_KEY")
    if not key:
        print("COMPOSIO_API_KEY not set; research agent remains fully runnable without it.")
        return
    from composio import Composio
    composio=Composio(api_key=key)
    session=composio.sessions.create(user_id="product-ops-research", mcp=True)
    print("Composio session created.")
    print("MCP URL:", session.mcp.url)
    print("MCP headers:", list((session.mcp.headers or {}).keys()))

if __name__=="__main__":
    main()

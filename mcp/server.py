"""
mcp/server.py — BeautyAI Model Context Protocol (MCP) Server.
Standard entrypoint exposing BeautyAI tools to external AI Agents (Claude Desktop, Cursor, Antigravity).

Usage:
  python mcp/server.py
"""

import sys
import os
import json
import logging
from typing import Dict, Any

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from mcp.tools import (
    tool_search_products,
    tool_get_product_detail,
    tool_analyze_ingredients,
    tool_recommend_skin_quiz,
    tool_get_similar_products,
    tool_get_bought_together,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("BeautyAI-MCP")

TOOLS_REGISTRY = {
    "search_products": {
        "description": "Search and filter 8,494 Sephora products by query, category, brand, price, and rating.",
        "handler": tool_search_products,
    },
    "get_product_detail": {
        "description": "Retrieve full product specification, ingredients, and rating for a specific product_id.",
        "handler": tool_get_product_detail,
    },
    "analyze_ingredients": {
        "description": "Analyze cosmetic ingredient text for irritants, acne-causing compounds, and safety.",
        "handler": tool_analyze_ingredients,
    },
    "recommend_skin_quiz": {
        "description": "Run the 4-tier deterministic skin quiz scoring algorithm for a skin profile.",
        "handler": tool_recommend_skin_quiz,
    },
    "get_similar_products": {
        "description": "Find top-K similar products using TF-IDF content-based cosine similarity.",
        "handler": tool_get_similar_products,
    },
    "get_bought_together": {
        "description": "Get products frequently bought or reviewed together using Apriori Association Rules.",
        "handler": tool_get_bought_together,
    },
}


def handle_rpc(request: Dict[str, Any]) -> Dict[str, Any]:
    """Process incoming JSON-RPC style requests from MCP clients."""
    req_id = request.get("id", 1)
    method = request.get("method")
    params = request.get("params", {})

    if method == "tools/list":
        tools_list = [
            {"name": name, "description": meta["description"]}
            for name, meta in TOOLS_REGISTRY.items()
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools_list}}

    if method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        if tool_name not in TOOLS_REGISTRY:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Tool '{tool_name}' not found"},
            }

        try:
            handler = TOOLS_REGISTRY[tool_name]["handler"]
            result = handler(**arguments)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": result}}
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32000, "message": str(e)},
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method '{method}' not recognized"},
    }


def main():
    logger.info("BeautyAI MCP Server initialized. Listening on stdio...")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle_rpc(request)
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
        except Exception as e:
            logger.error(f"Fatal RPC processing error: {e}")


if __name__ == "__main__":
    main()

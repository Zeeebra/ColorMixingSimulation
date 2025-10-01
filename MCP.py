"""
FastMCP quickstart example.

cd to the `examples/snippets/clients` directory and run:
    uv run server fastmcp_quickstart stdio
"""


from mcp.server.fastmcp import FastMCP

# Create an MCP server
mcp = FastMCP("Demo")
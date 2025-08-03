# Fixed Errors

The following errors have been resolved:

1. **Python boolean error**: Changed `true` to `True` in mcp_sse.py:236
2. **Missing MCP methods**: Implemented `resources/list` and `prompts/list` methods that return empty lists

Both errors that were causing the MCP server to fail have been fixed.
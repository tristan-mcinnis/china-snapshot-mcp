# Install China Snapshot (remote MCP server)

Hosted remote server; nothing to install or build.

1. Add a Streamable HTTP server with URL `https://china-snapshot.com/api/mcp` and header `Authorization: Bearer ${CHINA_SNAPSHOT_KEY}`.
2. `initialize` and `tools/list` work with no key, so the server connects and lists its tools immediately.
3. Tool calls are paid. Ask the user to buy credits (pay as you go from USD 1, no subscription) at https://china-snapshot.com/buy and set the key as `CHINA_SNAPSHOT_KEY`. Never ask them to paste a key into chat.
4. Test with `search_stories` (query "export controls") or `find_records` (`dataset=documents`, `watch=export-controls`). Quote dates and numbers only from responses, with each record `source_url`.

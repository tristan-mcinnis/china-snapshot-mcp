#!/usr/bin/env python3
"""Read-only MCP example. Discovery is keyless; record and change reads need a funded key (paid credits)."""
import argparse
from datetime import datetime
import json
import os
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ENDPOINT = "https://china-snapshot.com/api/mcp"


def rpc(method, params=None, key=None):
    headers = {"Content-Type": "application/json", "Accept": "application/json",
               "MCP-Protocol-Version": "2025-06-18"}
    if key:
        headers["Authorization"] = "Bearer " + key
    body = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        body["params"] = params
    request = Request(ENDPOINT, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
    except HTTPError as error:
        error.close()
        hints = {401: "Set a valid CHINA_SNAPSHOT_KEY.",
                 402: "This operation needs a key with prepaid credits (pay as you go from USD 1 at https://china-snapshot.com/buy).",
                 429: "Rate or monthly allowance reached; retry according to the service limits."}
        raise RuntimeError(f"HTTP {error.code}. {hints.get(error.code, 'Check service status and request arguments.')}") from None
    except (TimeoutError, OSError):
        raise RuntimeError("Could not reach the MCP endpoint or the connection timed out. Check your network and retry.") from None
    except ValueError:
        raise RuntimeError("Could not read a JSON response from the MCP endpoint.") from None
    if "error" in result:
        # Do not echo credentials, response bodies or user-supplied request arguments.
        raise RuntimeError(f"MCP request failed (code {result['error'].get('code', 'unknown')}).")
    payload = result["result"]
    if payload.get("isError"):
        raise RuntimeError("MCP tool reported a failure; check arguments and that the key has credits.")
    return payload.get("structuredContent", payload)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--records", action="store_true", help="Read one page of documents with a funded key.")
    action.add_argument("--changes-since", metavar="ISO_TIME", help="Read one page of changes with a paid key; timezone required.")
    parser.add_argument("--watch", default="export-controls", help="Reviewed watchlist slug; default export-controls.")
    parser.add_argument("--cursor", help="Continue a previous page with unchanged watch and action.")
    args = parser.parse_args(argv)
    if args.cursor and not (args.records or args.changes_since):
        parser.error("--cursor needs --records or --changes-since")
    if args.changes_since:
        try:
            since = datetime.fromisoformat(args.changes_since.replace("Z", "+00:00"))
            if since.utcoffset() is None:
                raise ValueError()
        except ValueError:
            parser.error("--changes-since needs an ISO-8601 instant with timezone")
    key = os.getenv("CHINA_SNAPSHOT_KEY", "").strip()
    if (args.records or args.changes_since) and not key:
        parser.error("Set CHINA_SNAPSHOT_KEY in your environment; do not pass it on the command line.")
    try:
        if args.records or args.changes_since:
            arguments = {"watch": args.watch, "limit": 5}
            if args.changes_since:
                arguments["since"] = args.changes_since
                name = "get_changes"
            else:
                arguments["dataset"] = "documents"
                name = "find_records"
            if args.cursor:
                arguments["cursor"] = args.cursor
            output = rpc("tools/call", {"name": name, "arguments": arguments}, key)
        else:
            rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                               "clientInfo": {"name": "china-snapshot-example", "version": "1.0.0"}})
            output = rpc("tools/list")
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

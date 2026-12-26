# utils/mcp.py
import itertools
import json
import logging

import requests

from google_colab_local.constants import GOOGLE_COLAB_MCP_URL, GOOGLE_DRIVE_MCP_URL
from .auth import get_drive_token_from_env, get_token_from_env

log = logging.getLogger(__name__)


class McpToolError(RuntimeError):
    pass


class MCPClient:
    def __init__(self, url: str, token_provider):
        self._url = url
        self._token_provider = token_provider
        self._ids = itertools.count(1)

    def call_tool(self, name: str, arguments: dict | None = None, timeout: int = 660) -> dict:
        headers = {
            "Authorization": f"Bearer {self._token_provider()}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        payload = {
            "jsonrpc": "2.0",
            "id": next(self._ids),
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments or {}},
        }
        log.debug("MCP call: %s", name)
        resp = requests.post(self._url, json=payload, headers=headers, timeout=timeout)
        resp.raise_for_status()
        body = self._parse_body(resp)

        if "error" in body:
            raise McpToolError(f"{name} failed: {body['error']}")
        return self._unwrap(name, body["result"])

    @staticmethod
    def _parse_body(resp: requests.Response) -> dict:
        if resp.headers.get("content-type", "").startswith("text/event-stream"):
            body = None
            for line in resp.text.splitlines():
                if line.startswith("data:"):
                    body = json.loads(line[len("data:"):].strip())
            if body is None:
                raise McpToolError("Empty event stream from MCP server")
            return body
        return resp.json()

    @staticmethod
    def _unwrap(name: str, result: dict) -> dict:
        if result.get("isError"):
            raise McpToolError(f"{name} returned an error: {result.get('content')}")
        if isinstance(result.get("structuredContent"), dict):
            return result["structuredContent"]
        for block in result.get("content", []):
            if block.get("type") == "text":
                try:
                    return json.loads(block["text"])
                except json.JSONDecodeError:
                    continue
        raise McpToolError(f"Could not read result of {name}: {list(result)}")


class ColabMCPClient(MCPClient):
    def __init__(self, token_provider=get_token_from_env):
        super().__init__(GOOGLE_COLAB_MCP_URL, token_provider)


class DriveMCPClient(MCPClient):
    def __init__(self, token_provider=get_drive_token_from_env):
        super().__init__(GOOGLE_DRIVE_MCP_URL, token_provider)

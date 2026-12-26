"""Helpers for Colab MCP runtime tools."""
import uuid

from google_colab_local.colab_utils.mcp import ColabMCPClient


def list_runtime_specs(client: ColabMCPClient | None = None) -> list[dict]:
    """List runtime specs and whether the user is eligible for each."""
    client = client or ColabMCPClient()
    return client.call_tool("list_runtime_specs").get("runtimeSpecs", [])


def list_runtimes(client: ColabMCPClient | None = None) -> list[dict]:
    """List the user's Colab runtimes."""
    client = client or ColabMCPClient()
    return client.call_tool("list_runtimes").get("runtimes", [])


def get_runtime(name: str, client: ColabMCPClient | None = None) -> dict:
    """Get a runtime by name, e.g. ``runtimes/{runtime_id}``."""
    client = client or ColabMCPClient()
    return client.call_tool("get_runtime", {"name": name})


def create_runtime(
    runtime_spec: dict,
    runtime_id: str | None = None,
    request_id: str | None = None,
    version: str | None = None,
    client: ColabMCPClient | None = None,
) -> dict:
    """Create a runtime and wait until it's ready.

    ``runtime_spec`` is the spec key from ``list_runtime_specs`` (the ``key``
    field of an eligible spec), e.g.
    ``{"variant": "VARIANT_CPU", "accelerator": "NONE", "shape": "SHAPE_STANDARD"}``.
    A new UUID4 ``request_id`` is generated when not supplied so retries are
    idempotent.
    """
    client = client or ColabMCPClient()
    runtime: dict = {"runtimeSpec": runtime_spec}
    if version is not None:
        runtime["version"] = version
    arguments: dict = {
        "runtime": runtime,
        "requestId": request_id or str(uuid.uuid4()),
    }
    if runtime_id is not None:
        arguments["runtimeId"] = runtime_id
    return client.call_tool("create_runtime", arguments)


def delete_runtime(
    name: str,
    allow_missing: bool = False,
    client: ColabMCPClient | None = None,
) -> dict:
    """Delete a runtime, e.g. ``runtimes/{runtime_id}`` and everything on it."""
    client = client or ColabMCPClient()
    arguments: dict = {"name": name}
    if allow_missing:
        arguments["allowMissing"] = True
    return client.call_tool("delete_runtime", arguments)

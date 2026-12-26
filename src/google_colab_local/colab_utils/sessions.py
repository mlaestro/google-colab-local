"""Helpers for Colab MCP session and code execution tools."""
import uuid

from google_colab_local.colab_utils.mcp import ColabMCPClient


def list_sessions(
    runtime: str,
    client: ColabMCPClient | None = None,
) -> list[dict]:
    """List open sessions on a runtime, e.g. ``runtimes/{runtime_id}``."""
    client = client or ColabMCPClient()
    return client.call_tool("list_sessions", {"parent": runtime}).get("sessions", [])


def create_session(
    runtime: str,
    session_id: str | None = None,
    client: ColabMCPClient | None = None,
) -> str:
    """Open a session on a runtime and return its name.

    ``runtime`` is e.g. ``runtimes/{runtime_id}``. The returned name is
    ``runtimes/{runtime_id}/sessions/{session_id}``. If ``session_id`` is
    omitted the server generates one; passing the same ID again is safe and
    returns the existing session.
    """
    client = client or ColabMCPClient()
    arguments: dict = {"parent": runtime}
    if session_id is not None:
        arguments["sessionId"] = session_id
    return client.call_tool("create_session", arguments)["name"]


def delete_session(session: str, client: ColabMCPClient | None = None) -> dict:
    """Close a session, e.g. ``runtimes/{runtime_id}/sessions/{session_id}``."""
    client = client or ColabMCPClient()
    return client.call_tool("delete_session", {"name": session})


def execute_code(
    code: str,
    session: str | None = None,
    runtime: str | None = None,
    execution_id: str | None = None,
    client: ColabMCPClient | None = None,
) -> dict:
    """Run Python code in a Colab session or runtime.

    Provide exactly one of ``session`` (stateful, shared kernel) or ``runtime``
    (runs in a new session). For sessions a new UUID is generated for
    ``execution_id`` when not supplied so the call can be retried safely.

    Returns the ``execute_code`` result dict with ``stdout``, ``stderr``,
    ``result``, ``executionError``, ``executionId``, ``session`` and
    ``outputTruncated``.
    """
    if (session is None) == (runtime is None):
        raise ValueError("Provide exactly one of 'session' or 'runtime'")

    client = client or ColabMCPClient()
    arguments: dict = {"code": code}
    if session is not None:
        arguments["session"] = session
        arguments["executionId"] = execution_id or str(uuid.uuid4())
    else:
        arguments["runtime"] = runtime
        if execution_id is not None:
            arguments["executionId"] = execution_id
    return client.call_tool("execute_code", arguments)

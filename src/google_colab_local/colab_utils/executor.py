import uuid

from google_colab_local.colab_utils.mcp import ColabMCPClient
from google_colab_local.colab_utils.notebook import CellOutput


class ColabExecutor:
    """Runs code on a Colab runtime; all cells share one kernel session."""

    def __init__(self, runtime: str, client: ColabMCPClient | None = None,
                 session_id: str | None = None):
        # runtime looks like "runtimes/{runtime_id}" (from list_runtimes)
        self.client = client or ColabMCPClient()
        self.session = f"{runtime}/sessions/{session_id or uuid.uuid4()}"

    def execute(self, code: str) -> CellOutput:
        data = self.client.call_tool(
            "execute_code", {"code": code, "session": self.session}
        )
        return CellOutput(
            stdout=data.get("stdout", ""),
            stderr=data.get("stderr", ""),
            result=data.get("result"),
            error=data.get("executionError"),
        )

    def close(self) -> None:
        self.client.call_tool("delete_session", {"name": self.session})

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
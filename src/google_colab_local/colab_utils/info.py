# utils/colab.py
from google_colab_local.colab_utils.mcp import ColabMCPClient


def get_subscription(client: ColabMCPClient | None = None) -> str:
    client = client or ColabMCPClient()
    return client.call_tool("get_subscription")["tier"]
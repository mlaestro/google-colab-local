import base64

from google_colab_local.colab_utils.drive import (
    FOLDER_MIME_TYPE,
    create_folder,
    upload_file,
)
from google_colab_local.colab_utils.mcp import DriveMCPClient


class FakeClient:
    def __init__(self, data):
        self.data = data
        self.calls = []

    def call_tool(self, name, arguments=None, **kwargs):
        self.calls.append((name, arguments))
        return self.data


def test_upload_file(tmp_path):
    path = tmp_path / "hello.txt"
    path.write_bytes(b"hello drive")
    client = FakeClient({"id": "file123", "title": "hello.txt"})

    result = upload_file(path, client=client)

    assert result == {"id": "file123", "title": "hello.txt"}
    name, arguments = client.calls[0]
    assert name == "create_file"
    assert arguments == {
        "title": "hello.txt",
        "base64Content": base64.b64encode(b"hello drive").decode("ascii"),
        "contentMimeType": "text/plain",
    }


def test_upload_file_with_options(tmp_path):
    path = tmp_path / "data.bin"
    path.write_bytes(b"\x00\x01")
    client = FakeClient({"id": "file123"})

    upload_file(
        str(path),
        parent_id="folder123",
        title="Custom title",
        content_mime_type="application/x-custom",
        disable_conversion_to_google_type=True,
        client=client,
    )

    name, arguments = client.calls[0]
    assert name == "create_file"
    assert arguments == {
        "title": "Custom title",
        "base64Content": base64.b64encode(b"\x00\x01").decode("ascii"),
        "contentMimeType": "application/x-custom",
        "parentId": "folder123",
        "disableConversionToGoogleType": True,
    }


def test_upload_file_default_mime_type(tmp_path):
    path = tmp_path / "unknown.unknownext"
    path.write_bytes(b"abc")
    client = FakeClient({})

    upload_file(path, client=client)

    assert client.calls[0][1]["contentMimeType"] == "application/octet-stream"


def test_create_folder():
    client = FakeClient({"id": "folder123", "title": "experiments"})

    result = create_folder("experiments", client=client)

    assert result == {"id": "folder123", "title": "experiments"}
    assert client.calls == [
        (
            "create_file",
            {"title": "experiments", "contentMimeType": FOLDER_MIME_TYPE},
        )
    ]


def test_create_folder_with_parent():
    client = FakeClient({"id": "folder456"})

    create_folder("nested", parent_id="folder123", client=client)

    assert client.calls == [
        (
            "create_file",
            {
                "title": "nested",
                "contentMimeType": FOLDER_MIME_TYPE,
                "parentId": "folder123",
            },
        )
    ]


def test_drive_mcp_client_uses_drive_endpoint_and_token(monkeypatch):
    captured = {}

    class Response:
        headers = {"content-type": "application/json"}

        def raise_for_status(self):
            pass

        def json(self):
            return {"result": {"structuredContent": {"id": "file123"}}}

    def fake_post(url, json=None, headers=None, timeout=None):
        captured.update(url=url, json=json, headers=headers, timeout=timeout)
        return Response()

    monkeypatch.setenv("GOOGLE_DRIVE_TOKEN", "drive-token")
    monkeypatch.setattr(
        "google_colab_local.colab_utils.mcp.requests.post", fake_post
    )

    result = DriveMCPClient().call_tool("create_file", {"title": "x"})

    assert result == {"id": "file123"}
    assert captured["url"] == "https://drivemcp.googleapis.com/mcp/v1"
    assert captured["headers"]["Authorization"] == "Bearer drive-token"
    assert captured["json"]["params"]["name"] == "create_file"
    assert captured["json"]["params"]["arguments"] == {"title": "x"}

import uuid

from google_colab_local.colab_utils.runtimes import (
    create_runtime,
    delete_runtime,
    get_runtime,
    list_runtime_specs,
    list_runtimes,
)

SPEC = {
    "variant": "VARIANT_CPU",
    "accelerator": "NONE",
    "shape": "SHAPE_STANDARD",
}


class FakeClient:
    def __init__(self, data):
        self.data = data
        self.calls = []

    def call_tool(self, name, arguments=None, **kwargs):
        self.calls.append((name, arguments))
        return self.data


def test_list_runtime_specs():
    client = FakeClient({"runtimeSpecs": [{"key": SPEC, "eligible": True}]})

    specs = list_runtime_specs(client)

    assert specs == [{"key": SPEC, "eligible": True}]
    assert client.calls == [("list_runtime_specs", None)]


def test_list_runtimes():
    client = FakeClient({"runtimes": [{"name": "runtimes/abc"}]})

    assert list_runtimes(client) == [{"name": "runtimes/abc"}]
    assert client.calls == [("list_runtimes", None)]


def test_get_runtime():
    client = FakeClient({"name": "runtimes/abc"})

    assert get_runtime("runtimes/abc", client) == {"name": "runtimes/abc"}
    assert client.calls == [("get_runtime", {"name": "runtimes/abc"})]


def test_create_runtime_generates_request_id():
    client = FakeClient({"name": "runtimes/abc"})

    assert create_runtime(SPEC, client=client) == {"name": "runtimes/abc"}

    name, arguments = client.calls[0]
    assert name == "create_runtime"
    assert arguments["runtime"] == {"runtimeSpec": SPEC}
    assert uuid.UUID(arguments["requestId"]).version == 4
    assert "runtimeId" not in arguments


def test_create_runtime_passes_optional_fields():
    client = FakeClient({"name": "runtimes/my-runtime"})
    request_id = str(uuid.uuid4())

    create_runtime(
        SPEC,
        runtime_id="my-runtime",
        request_id=request_id,
        version="2026.01",
        client=client,
    )

    name, arguments = client.calls[0]
    assert name == "create_runtime"
    assert arguments == {
        "runtime": {"runtimeSpec": SPEC, "version": "2026.01"},
        "runtimeId": "my-runtime",
        "requestId": request_id,
    }


def test_delete_runtime():
    client = FakeClient({})

    assert delete_runtime("runtimes/abc", client=client) == {}
    assert client.calls == [("delete_runtime", {"name": "runtimes/abc"})]


def test_delete_runtime_allow_missing():
    client = FakeClient({})

    delete_runtime("runtimes/abc", allow_missing=True, client=client)

    assert client.calls == [
        ("delete_runtime", {"name": "runtimes/abc", "allowMissing": True})
    ]

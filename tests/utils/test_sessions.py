import uuid

import pytest

from google_colab_local.colab_utils.sessions import (
    create_session,
    delete_session,
    execute_code,
    list_sessions,
)


class FakeClient:
    def __init__(self, data):
        self.data = data
        self.calls = []

    def call_tool(self, name, arguments=None, **kwargs):
        self.calls.append((name, arguments))
        return self.data


def test_list_sessions():
    client = FakeClient(
        {"sessions": [{"name": "runtimes/abc/sessions/s1"}]}
    )

    sessions = list_sessions("runtimes/abc", client)

    assert sessions == [{"name": "runtimes/abc/sessions/s1"}]
    assert client.calls == [("list_sessions", {"parent": "runtimes/abc"})]


def test_create_session():
    client = FakeClient({"name": "runtimes/abc/sessions/s1"})

    name = create_session("runtimes/abc", client=client)

    assert name == "runtimes/abc/sessions/s1"
    assert client.calls == [("create_session", {"parent": "runtimes/abc"})]


def test_create_session_with_id():
    client = FakeClient({"name": "runtimes/abc/sessions/s1"})

    create_session("runtimes/abc", session_id="s1", client=client)

    assert client.calls == [
        ("create_session", {"parent": "runtimes/abc", "sessionId": "s1"})
    ]


def test_delete_session():
    client = FakeClient({})

    assert delete_session("runtimes/abc/sessions/s1", client) == {}
    assert client.calls == [
        ("delete_session", {"name": "runtimes/abc/sessions/s1"})
    ]


def test_execute_code_on_session_generates_execution_id():
    client = FakeClient({"stdout": "hi\n", "result": "3"})

    result = execute_code(
        "print('hi')\n1 + 2",
        session="runtimes/abc/sessions/s1",
        client=client,
    )

    assert result == {"stdout": "hi\n", "result": "3"}
    name, arguments = client.calls[0]
    assert name == "execute_code"
    assert arguments["code"] == "print('hi')\n1 + 2"
    assert arguments["session"] == "runtimes/abc/sessions/s1"
    assert "runtime" not in arguments
    assert uuid.UUID(arguments["executionId"]).version == 4


def test_execute_code_with_explicit_execution_id():
    client = FakeClient({})
    execution_id = str(uuid.uuid4())

    execute_code(
        "x = 1",
        session="runtimes/abc/sessions/s1",
        execution_id=execution_id,
        client=client,
    )

    assert client.calls[0][1]["executionId"] == execution_id


def test_execute_code_on_runtime():
    client = FakeClient({"session": "runtimes/abc/sessions/new"})

    execute_code("x = 1", runtime="runtimes/abc", client=client)

    name, arguments = client.calls[0]
    assert name == "execute_code"
    assert arguments == {"code": "x = 1", "runtime": "runtimes/abc"}


@pytest.mark.parametrize("targets", [{}, {"session": "s", "runtime": "r"}])
def test_execute_code_requires_exactly_one_target(targets):
    client = FakeClient({})

    with pytest.raises(ValueError):
        execute_code("x = 1", client=client, **targets)

    assert client.calls == []

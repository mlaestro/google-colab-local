import json

import pytest

from google_colab_local import cli


def test_subscription_command_prints_tier(monkeypatch, capsys):
    monkeypatch.setattr(cli, "get_subscription", lambda: "SUBSCRIPTION_TIER_PRO")

    cli.main(["subscription"])

    assert capsys.readouterr().out.strip() == "SUBSCRIPTION_TIER_PRO"


def test_subscription_command_missing_token(monkeypatch, capsys):
    def fail():
        raise RuntimeError("GOOGLE_COLAB_TOKEN is not set")

    monkeypatch.setattr(cli, "get_subscription", fail)

    with pytest.raises(SystemExit) as exc:
        cli.main(["subscription"])

    assert exc.value.code == 1
    assert "GOOGLE_COLAB_TOKEN is not set" in capsys.readouterr().err


def test_list_runtimes(monkeypatch, capsys):
    monkeypatch.setattr(cli, "list_runtimes", lambda: [{"name": "runtimes/a"}])

    cli.main(["list-runtimes"])

    assert json.loads(capsys.readouterr().out) == [{"name": "runtimes/a"}]


def test_list_runtime_specs(monkeypatch, capsys):
    monkeypatch.setattr(
        cli,
        "list_runtime_specs",
        lambda: [{"key": {"variant": "VARIANT_CPU"}, "eligible": True}],
    )

    cli.main(["list-runtime-specs"])

    assert json.loads(capsys.readouterr().out) == [
        {"key": {"variant": "VARIANT_CPU"}, "eligible": True}
    ]


def test_get_runtime(monkeypatch, capsys):
    calls = []

    def fake(name):
        calls.append(name)
        return {"name": name}

    monkeypatch.setattr(cli, "get_runtime", fake)

    cli.main(["get-runtime", "runtimes/a"])

    assert calls == ["runtimes/a"]
    assert json.loads(capsys.readouterr().out) == {"name": "runtimes/a"}


def test_create_runtime(monkeypatch, capsys):
    calls = []

    def fake(spec, runtime_id=None, request_id=None, version=None):
        calls.append((spec, runtime_id, request_id, version))
        return {"name": "runtimes/a"}

    monkeypatch.setattr(cli, "create_runtime", fake)

    cli.main(
        [
            "create-runtime",
            "--variant",
            "VARIANT_GPU",
            "--accelerator",
            "T4",
            "--shape",
            "SHAPE_HIGHMEM",
            "--runtime-id",
            "a",
            "--request-id",
            "req",
            "--version",
            "v1",
        ]
    )

    assert calls == [
        (
            {
                "variant": "VARIANT_GPU",
                "accelerator": "T4",
                "shape": "SHAPE_HIGHMEM",
            },
            "a",
            "req",
            "v1",
        )
    ]
    assert json.loads(capsys.readouterr().out) == {"name": "runtimes/a"}


def test_delete_runtime(monkeypatch, capsys):
    calls = []

    def fake(name, allow_missing=False):
        calls.append((name, allow_missing))
        return {}

    monkeypatch.setattr(cli, "delete_runtime", fake)

    cli.main(["delete-runtime", "runtimes/a", "--allow-missing"])

    assert calls == [("runtimes/a", True)]
    assert json.loads(capsys.readouterr().out) == {}


def test_list_sessions(monkeypatch, capsys):
    calls = []

    def fake(runtime):
        calls.append(runtime)
        return [{"name": "runtimes/a/sessions/s"}]

    monkeypatch.setattr(cli, "list_sessions", fake)

    cli.main(["list-sessions", "runtimes/a"])

    assert calls == ["runtimes/a"]
    assert json.loads(capsys.readouterr().out) == [
        {"name": "runtimes/a/sessions/s"}
    ]


def test_create_session(monkeypatch, capsys):
    calls = []

    def fake(runtime, session_id=None):
        calls.append((runtime, session_id))
        return "runtimes/a/sessions/s"

    monkeypatch.setattr(cli, "create_session", fake)

    cli.main(["create-session", "runtimes/a", "--session-id", "s"])

    assert calls == [("runtimes/a", "s")]
    assert capsys.readouterr().out.strip() == "runtimes/a/sessions/s"


def test_delete_session(monkeypatch, capsys):
    calls = []

    def fake(session):
        calls.append(session)
        return {}

    monkeypatch.setattr(cli, "delete_session", fake)

    cli.main(["delete-session", "runtimes/a/sessions/s"])

    assert calls == ["runtimes/a/sessions/s"]
    assert json.loads(capsys.readouterr().out) == {}


def test_execute_code(monkeypatch, capsys):
    calls = []

    def fake(code, session=None, runtime=None, execution_id=None):
        calls.append((code, session, runtime, execution_id))
        return {"stdout": "hi\n", "result": "", "executionError": None}

    monkeypatch.setattr(cli, "execute_code", fake)

    cli.main(
        [
            "execute-code",
            "print('hi')",
            "--session",
            "runtimes/a/sessions/s",
            "--execution-id",
            "e1",
        ]
    )

    assert calls == [("print('hi')", "runtimes/a/sessions/s", None, "e1")]
    assert json.loads(capsys.readouterr().out) == {
        "stdout": "hi\n",
        "result": "",
        "executionError": None,
    }


def test_execute_code_from_file(monkeypatch, tmp_path, capsys):
    script = tmp_path / "script.py"
    script.write_text("print('from file')\n")
    calls = []

    def fake(code, session=None, runtime=None, execution_id=None):
        calls.append((code, session, runtime, execution_id))
        return {}

    monkeypatch.setattr(cli, "execute_code", fake)

    cli.main(["execute-code", "--file", str(script), "--runtime", "runtimes/a"])

    assert calls == [("print('from file')\n", None, "runtimes/a", None)]


def test_execute_code_requires_target(capsys):
    with pytest.raises(SystemExit):
        cli.main(["execute-code", "print(1)"])

    assert "one of the arguments" in capsys.readouterr().err


def test_drive_upload_file(monkeypatch, tmp_path, capsys):
    path = tmp_path / "script.py"
    path.write_text("print(1)\n")
    calls = []

    def fake(
        file_path,
        parent_id=None,
        title=None,
        content_mime_type=None,
        disable_conversion_to_google_type=False,
    ):
        calls.append(
            (
                str(file_path),
                parent_id,
                title,
                content_mime_type,
                disable_conversion_to_google_type,
            )
        )
        return {"id": "file123", "title": "script.py"}

    monkeypatch.setattr(cli, "upload_drive_file", fake)

    cli.main(
        [
            "drive-upload-file",
            str(path),
            "--parent-id",
            "folder123",
            "--title",
            "My Script",
            "--mime-type",
            "text/plain",
            "--no-convert",
        ]
    )

    assert calls == [
        (str(path), "folder123", "My Script", "text/plain", True)
    ]
    assert json.loads(capsys.readouterr().out) == {
        "id": "file123",
        "title": "script.py",
    }


def test_drive_create_folder(monkeypatch, capsys):
    calls = []

    def fake(title, parent_id=None):
        calls.append((title, parent_id))
        return {"id": "folder123", "title": title}

    monkeypatch.setattr(cli, "create_drive_folder", fake)

    cli.main(["drive-create-folder", "experiments", "--parent-id", "folder123"])

    assert calls == [("experiments", "folder123")]
    assert json.loads(capsys.readouterr().out) == {
        "id": "folder123",
        "title": "experiments",
    }


def test_drive_upload_file_missing_token(monkeypatch, tmp_path, capsys):
    path = tmp_path / "file.txt"
    path.write_text("hi")

    def fail(*args, **kwargs):
        raise RuntimeError("GOOGLE_DRIVE_TOKEN is not set")

    monkeypatch.setattr(cli, "upload_drive_file", fail)

    with pytest.raises(SystemExit) as exc:
        cli.main(["drive-upload-file", str(path)])

    assert exc.value.code == 1
    assert "GOOGLE_DRIVE_TOKEN is not set" in capsys.readouterr().err

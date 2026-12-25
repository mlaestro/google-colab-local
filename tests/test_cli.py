import pytest

from google_colab_local import cli


def test_subscription_command_prints_tier(monkeypatch, capsys):
    monkeypatch.setattr(cli, "get_subscription", lambda: "SUBSCRIPTION_TIER_PRO")
    monkeypatch.setattr("sys.argv", ["google-colab-local", "subscription"])

    cli.main()

    assert capsys.readouterr().out.strip() == "SUBSCRIPTION_TIER_PRO"


def test_subscription_command_missing_token(monkeypatch, capsys):
    def fail():
        raise RuntimeError("GOOGLE_COLAB_TOKEN is not set")

    monkeypatch.setattr(cli, "get_subscription", fail)
    monkeypatch.setattr("sys.argv", ["google-colab-local", "subscription"])

    with pytest.raises(SystemExit) as exc:
        cli.main()

    assert exc.value.code == 1
    assert "GOOGLE_COLAB_TOKEN is not set" in capsys.readouterr().err

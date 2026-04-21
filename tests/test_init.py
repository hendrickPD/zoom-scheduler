"""Tests for the zoom-schedule-init interactive setup command."""

from pathlib import Path

from click.testing import CliRunner

from zoom_scheduler.init_cli import main as init_main


def test_init_prompts_and_writes_env(tmp_path: Path):
    env_file = tmp_path / ".env"
    runner = CliRunner()

    # Inputs in order: account id, client id, client secret, secret confirm, host email.
    inputs = "\n".join(
        [
            "acc_123",
            "cid_abc",
            "secret_xyz",
            "secret_xyz",
            "host@example.com",
            "",
        ]
    )
    result = runner.invoke(init_main, ["--env-file", str(env_file)], input=inputs)

    assert result.exit_code == 0, result.output
    assert env_file.exists()

    written = env_file.read_text()
    assert "ZOOM_ACCOUNT_ID=acc_123\n" in written
    assert "ZOOM_CLIENT_ID=cid_abc\n" in written
    assert "ZOOM_CLIENT_SECRET=secret_xyz\n" in written
    assert "ZOOM_HOST_EMAIL=host@example.com\n" in written


def test_init_aborts_when_env_exists_and_user_declines(tmp_path: Path):
    env_file = tmp_path / ".env"
    env_file.write_text("ZOOM_ACCOUNT_ID=existing\n")
    runner = CliRunner()

    result = runner.invoke(init_main, ["--env-file", str(env_file)], input="n\n")

    assert result.exit_code != 0
    assert env_file.read_text() == "ZOOM_ACCOUNT_ID=existing\n"


def test_init_rejects_empty_value(tmp_path: Path):
    env_file = tmp_path / ".env"
    runner = CliRunner()

    # Empty account id triggers abort before other prompts run.
    result = runner.invoke(init_main, ["--env-file", str(env_file)], input="\n")

    assert result.exit_code != 0
    assert not env_file.exists()

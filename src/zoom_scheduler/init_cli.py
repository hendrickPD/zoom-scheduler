"""Interactive credential setup: prompt for Zoom credentials and write .env."""

from pathlib import Path

import click

REQUIRED_VARS = [
    ("ZOOM_ACCOUNT_ID", "Zoom Account ID", False),
    ("ZOOM_CLIENT_ID", "Zoom Client ID", False),
    ("ZOOM_CLIENT_SECRET", "Zoom Client Secret", True),
    ("ZOOM_HOST_EMAIL", "Zoom host email (licensed user)", False),
]


@click.command()
@click.option(
    "--env-file",
    default=".env",
    show_default=True,
    type=click.Path(dir_okay=False, path_type=Path),
    help="Path to the .env file to write.",
)
def main(env_file: Path) -> None:
    """Prompt for Zoom Server-to-Server OAuth credentials and write them to .env."""
    if env_file.exists():
        click.confirm(f"{env_file} already exists. Overwrite?", abort=True)

    click.echo("Enter Zoom Server-to-Server OAuth credentials from the Zoom Marketplace.")
    click.echo("See README 'Zoom Marketplace setup' for where to find each value.\n")

    values: dict[str, str] = {}
    for key, label, hide in REQUIRED_VARS:
        value = click.prompt(
            label,
            hide_input=hide,
            confirmation_prompt=hide,
        ).strip()
        if not value:
            click.echo(f"{key} cannot be empty.", err=True)
            raise click.Abort()
        values[key] = value

    content = "".join(f"{k}={v}\n" for k, v in values.items())
    env_file.write_text(content)
    try:
        env_file.chmod(0o600)
    except OSError:
        pass
    click.echo(f"\nWrote {env_file}. Try: zoom-schedule --dry-run --topic test --start '2026-04-22 14:00' --duration 30")


if __name__ == "__main__":
    main()

"""Console script for realtime_py."""

import typer
from rich.console import Console

from realtime_py import utils

app = typer.Typer()
console = Console()


@app.command()
def main() -> None:
    """Console script for realtime_py."""
    console.print("Replace this message by putting your code into realtime_py.cli.main")
    console.print("See Typer documentation at https://typer.tiangolo.com/")
    utils.do_something_useful()


if __name__ == "__main__":
    app()

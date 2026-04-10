# realtime_py

![PyPI version](https://img.shields.io/pypi/v/realtime_py.svg)

python stuffs for realtime

* [GitHub](https://github.com/joeltjy/realtime_py/) | [PyPI](https://pypi.org/project/realtime_py/) | [Documentation](https://joeltjy.github.io/realtime_py/)
* Created by [Joel Tan](github.com/joeltjy) | GitHub [@joeltjy](https://github.com/joeltjy) | PyPI [@joeltjy](https://pypi.org/user/joeltjy/)
* MIT License

## Features

* TODO

## Documentation

Documentation is built with [Zensical](https://zensical.org/) and deployed to GitHub Pages.

* **Live site:** https://joeltjy.github.io/realtime_py/
* **Preview locally:** `just docs-serve` (serves at http://localhost:8000)
* **Build:** `just docs-build`

API documentation is auto-generated from docstrings using [mkdocstrings](https://mkdocstrings.github.io/).

Docs deploy automatically on push to `main` via GitHub Actions. To enable this, go to your repo's Settings > Pages and set the source to **GitHub Actions**.

## Development

To set up for local development:

```bash
# Clone your fork
git clone git@github.com:your_username/realtime_py.git
cd realtime_py

# Install in editable mode with live updates
uv tool install --editable .
```

This installs the CLI globally but with live updates - any changes you make to the source code are immediately available when you run `realtime_py`.

Run tests:

```bash
uv run pytest
```

Run quality checks (format, lint, type check, test):

```bash
just qa
```

## Author

realtime_py was created in 2026 by Joel Tan.

Built with [Cookiecutter](https://github.com/cookiecutter/cookiecutter) and the [audreyfeldroy/cookiecutter-pypackage](https://github.com/audreyfeldroy/cookiecutter-pypackage) project template.

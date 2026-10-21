# gsearch

[简体中文](README.zh-CN.md)

> A lightweight command-line tool for opening Google Search results in your default browser, with support for web, images, news, and maps.

## Features

- Search the web, Google Images, Google News, or Google Maps.
- Print a correctly encoded search URL without launching a browser.
- Support Unicode queries and punctuation.
- Run on Python 3.11+ with no third-party runtime dependencies.

## Install

Create a virtual environment and install the package locally:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

This installs the `gsearch` command into the active virtual environment.

## Usage

```bash
# Standard web search
gsearch "how to inspect disk usage on Linux"

# Search specific Google services
gsearch --images "mountain landscapes"
gsearch --news "renewable energy"
gsearch --maps "public libraries"

# Print a URL without opening the browser
gsearch --print-url "café 東京 C++"

# Show all options
gsearch --help
```

The search query can be supplied as multiple arguments; they are joined with spaces. Select at most one search mode. With no mode option, `gsearch` uses regular web search.

## Tests

The test suite uses `pytest`. Its browser opener is mocked, and the tests do not access the public network or open a real browser.

```bash
python -m pip install pytest
python -m pytest
```

## How it works

`gsearch` builds a Google Search URL with Python's standard URL encoder. Unless `--print-url` is selected, it asks Python's `webbrowser` module to open that URL in the default browser.

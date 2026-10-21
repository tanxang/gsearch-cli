"""Open Google Search results from the command line."""

from __future__ import annotations

import argparse
import sys
import webbrowser
from collections.abc import Sequence
from urllib.parse import urlencode

SEARCH_TYPES = {
    "web": "",
    "images": "isch",
    "news": "nws",
    "maps": "lcl",
}


def build_search_url(query: str, mode: str = "web") -> str:
    """Return a Google Search URL for *query* and *mode*.

    Args:
        query: Search text, including any Unicode characters or punctuation.
        mode: One of ``web``, ``images``, ``news``, or ``maps``.

    Raises:
        ValueError: If the query is empty or the mode is unsupported.
    """
    if not query or not query.strip():
        raise ValueError("query must not be empty")
    if mode not in SEARCH_TYPES:
        allowed = ", ".join(SEARCH_TYPES)
        raise ValueError(f"invalid search mode {mode!r}; choose from {allowed}")

    params: list[tuple[str, str]] = [("q", query)]
    search_type = SEARCH_TYPES[mode]
    if search_type:
        params.append(("tbm", search_type))
    return "https://www.google.com/search?" + urlencode(params, encoding="utf-8", errors="strict")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gsearch",
        description="Open Google Search results in your default browser.",
        epilog="Example: gsearch \"how to inspect disk usage on Linux\"",
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--images", action="store_true", help="search Google Images")
    modes.add_argument("--news", action="store_true", help="search Google News")
    modes.add_argument("--maps", action="store_true", help="search Google Maps")
    parser.add_argument(
        "--print-url",
        action="store_true",
        help="print the search URL without opening a browser",
    )
    parser.add_argument("query", nargs="*", help="words to search for")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit status."""
    parser = _parser()
    args = parser.parse_args(argv)
    query = " ".join(args.query)
    if not query.strip():
        parser.error("a non-empty search query is required")

    mode = "images" if args.images else "news" if args.news else "maps" if args.maps else "web"
    try:
        url = build_search_url(query, mode)
    except ValueError as exc:
        parser.error(str(exc))

    if args.print_url:
        print(url)
        return 0

    try:
        opened = webbrowser.open(url)
    except Exception as exc:  # Browser launch failures should be useful to CLI users.
        print(f"gsearch: could not open the default browser: {exc}", file=sys.stderr)
        return 1
    if not opened:
        print("gsearch: the default browser could not be opened", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

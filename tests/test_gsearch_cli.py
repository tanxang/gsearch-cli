"""Tests for gsearch URL construction and command-line behavior."""

from __future__ import annotations

from urllib.parse import parse_qs, urlparse

import pytest

import gsearch_cli


@pytest.mark.parametrize(
    ("mode", "expected_tbm"),
    [("web", None), ("images", "isch"), ("news", "nws"), ("maps", "lcl")],
)
def test_url_construction_for_each_mode(mode: str, expected_tbm: str | None) -> None:
    url = gsearch_cli.build_search_url("linux disk usage", mode)
    parsed = urlparse(url)
    params = parse_qs(parsed.query)

    assert parsed.scheme == "https"
    assert parsed.netloc == "www.google.com"
    assert parsed.path == "/search"
    assert params["q"] == ["linux disk usage"]
    if expected_tbm is None:
        assert "tbm" not in params
    else:
        assert params["tbm"] == [expected_tbm]


def test_query_encoding_supports_unicode_and_punctuation() -> None:
    query = "café 東京: 50% + C++ & <Linux>?"
    url = gsearch_cli.build_search_url(query)

    assert parse_qs(urlparse(url).query)["q"] == [query]
    assert "%E6%9D%B1%E4%BA%AC" in url
    assert "%2B" in url
    assert "%26" in url


@pytest.mark.parametrize("query", ["", "   ", "\t\n"])
def test_empty_query_is_rejected_by_url_builder(query: str) -> None:
    with pytest.raises(ValueError, match="query must not be empty"):
        gsearch_cli.build_search_url(query)


def test_invalid_mode_is_rejected() -> None:
    with pytest.raises(ValueError, match="invalid search mode"):
        gsearch_cli.build_search_url("query", "video")


def test_print_url_does_not_open_browser(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def fail_if_opened(url: str) -> bool:
        pytest.fail(f"browser should not open: {url}")

    monkeypatch.setattr(gsearch_cli.webbrowser, "open", fail_if_opened)
    status = gsearch_cli.main(["--print-url", "hello", "world"])

    assert status == 0
    assert capsys.readouterr().out.strip() == gsearch_cli.build_search_url("hello world")


@pytest.mark.parametrize(
    ("option", "mode"),
    [("--images", "images"), ("--news", "news"), ("--maps", "maps")],
)
def test_mode_option_opens_expected_url(
    option: str, mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    opened_urls: list[str] = []

    def fake_open(url: str) -> bool:
        opened_urls.append(url)
        return True

    monkeypatch.setattr(gsearch_cli.webbrowser, "open", fake_open)
    status = gsearch_cli.main([option, "cat pictures"])

    assert status == 0
    assert opened_urls == [gsearch_cli.build_search_url("cat pictures", mode)]


def test_default_mode_opens_browser_with_search_url(monkeypatch: pytest.MonkeyPatch) -> None:
    opened_urls: list[str] = []
    monkeypatch.setattr(gsearch_cli.webbrowser, "open", lambda url: opened_urls.append(url) or True)

    assert gsearch_cli.main(["how", "to", "inspect", "disk", "usage"]) == 0
    assert opened_urls == [gsearch_cli.build_search_url("how to inspect disk usage")]


@pytest.mark.parametrize("argv", [[], ["--images"], ["--news", "   "]])
def test_empty_query_is_a_cli_argument_error(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as error:
        gsearch_cli.main(argv)

    assert error.value.code == 2
    captured = capsys.readouterr()
    assert "non-empty search query is required" in captured.err
    assert "usage:" in captured.err


def test_mutually_exclusive_modes_are_rejected(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as error:
        gsearch_cli.main(["--images", "--news", "query"])

    assert error.value.code == 2
    assert "not allowed with argument" in capsys.readouterr().err


def test_unknown_option_is_rejected(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as error:
        gsearch_cli.main(["--bogus", "query"])

    assert error.value.code == 2
    assert "unrecognized arguments" in capsys.readouterr().err


def test_browser_failure_reports_error(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(gsearch_cli.webbrowser, "open", lambda url: False)

    assert gsearch_cli.main(["query"]) == 1
    assert "default browser could not be opened" in capsys.readouterr().err

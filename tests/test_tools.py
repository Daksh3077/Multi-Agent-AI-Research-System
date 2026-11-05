from unittest.mock import Mock

import pytest
import requests

import tools


@pytest.fixture
def public_dns(monkeypatch):
    monkeypatch.setattr(tools.socket, "getaddrinfo", lambda *args: [(2, 1, 6, "", ("93.184.216.34", 443))])


@pytest.fixture
def response(monkeypatch, public_dns):
    response = Mock(status_code=200, headers={"Content-Type": "text/html; charset=utf-8"})
    response.__enter__ = Mock(return_value=response)
    response.__exit__ = Mock(return_value=False)
    response.iter_content.return_value = [b"<p>Useful evidence</p><script>bad()</script><nav>Menu</nav><footer>Footer</footer><style>.bad{}</style>"]
    monkeypatch.setattr(tools.requests, "get", Mock(return_value=response))
    return response


def test_search_format_and_limit(monkeypatch):
    client = Mock()
    client.search.return_value = {"results": [{"title": "Paper", "url": "https://example.org", "content": "x" * 400}]}
    monkeypatch.setattr(tools, "TavilyClient", Mock(return_value=client))
    text = tools.web_search.invoke({"query": " RAG "})
    client.search.assert_called_once_with(query="RAG", max_results=5)
    assert "Title: Paper\nURL: https://example.org\nSnippet: " + "x" * 300 + "\n" == text


def test_empty_search_results(monkeypatch):
    client = Mock()
    client.search.return_value = {"results": []}
    monkeypatch.setattr(tools, "TavilyClient", Mock(return_value=client))
    assert tools.web_search.invoke("query") == "No search results found."


def test_blank_query_rejected():
    with pytest.raises(ValueError):
        tools.web_search.invoke(" ")


@pytest.mark.parametrize("url", [
    "file:///etc/passwd", "ftp://example.org", "not a url",
    "https://user:password@example.org", "https://example.org:8080",
])
def test_invalid_url_rejected(url, public_dns):
    with pytest.raises(ValueError):
        tools.public_url(url)


@pytest.mark.parametrize("address", ["127.0.0.1", "10.0.0.1", "169.254.169.254", "::1", "fc00::1"])
def test_private_address_rejected(address, monkeypatch):
    monkeypatch.setattr(tools.socket, "getaddrinfo", lambda *a: [(2, 1, 6, "", (address, 80))])
    with pytest.raises(ValueError):
        tools.public_url("https://example.org")


def test_mixed_public_private_dns_rejected(monkeypatch):
    monkeypatch.setattr(tools.socket, "getaddrinfo", lambda *a: [
        (2, 1, 6, "", ("93.184.216.34", 80)), (2, 1, 6, "", ("127.0.0.1", 80)),
    ])
    with pytest.raises(ValueError):
        tools.public_url("https://example.org")


def test_scraper_removes_navigation_and_executable_text(response):
    assert tools.scrape_url.invoke("https://example.org") == "Useful evidence"
    assert tools.requests.get.call_args.kwargs["allow_redirects"] is False
    assert tools.requests.get.call_args.kwargs["timeout"] == 8


def test_scraper_limits_text(response):
    response.iter_content.return_value = [b"<p>" + b"x" * 4000 + b"</p>"]
    assert len(tools.scrape_url.invoke("https://example.org")) == 3000


@pytest.mark.parametrize("failure", ["http", "redirect", "binary", "oversized", "timeout"])
def test_unusable_pages_return_safe_error(failure, response):
    if failure == "http":
        response.raise_for_status.side_effect = requests.HTTPError("private details")
    elif failure == "redirect":
        response.status_code = 302
    elif failure == "binary":
        response.headers = {"Content-Type": "application/pdf"}
    elif failure == "oversized":
        response.iter_content.return_value = [b"x" * 1_000_001]
    else:
        tools.requests.get.side_effect = requests.Timeout("private details")
    text = tools.scrape_url.invoke("https://example.org")
    assert text == "Could not read this public page. Try another source URL."


def test_empty_page(response):
    response.iter_content.return_value = [b"<script>nothing</script>"]
    assert tools.scrape_url.invoke("https://example.org") == "No readable text found at this URL."

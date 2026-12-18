"""Read-only client for the public NANDA Index (github.com/projnanda/nanda-index-v2)."""

from typing import Any

import httpx

PERSONAL_PREFIX = "urn:air:host39.org:personal:"
TIMEOUT = 10.0


class IndexUnavailable(Exception):
    pass


def _get(api_url: str, path: str, params: dict[str, str]) -> httpx.Response:
    try:
        return httpx.get(f"{api_url.rstrip('/')}{path}", params=params, timeout=TIMEOUT)
    except httpx.HTTPError as exc:
        raise IndexUnavailable(str(exc)) from exc


def resolve(api_url: str, locator: str) -> dict[str, Any] | None:
    """The active Index entry for a locator, or None when it is not listed."""
    resp = _get(api_url, "/api/v1/resolve", {"locator": locator})
    if resp.status_code == 404:
        return None
    if resp.status_code != 200:
        raise IndexUnavailable(f"resolve returned {resp.status_code}")
    body: dict[str, Any] = resp.json()
    entry: dict[str, Any] = body.get("entry", body)
    return entry


def search(api_url: str, query: str, limit: int) -> list[dict[str, Any]]:
    resp = _get(api_url, "/api/v1/search", {"q": query})
    if resp.status_code != 200:
        raise IndexUnavailable(f"search returned {resp.status_code}")
    results: list[dict[str, Any]] = resp.json().get("results", [])
    return results[:limit]

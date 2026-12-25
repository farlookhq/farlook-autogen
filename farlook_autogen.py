import os
import re
from datetime import date
from urllib.parse import urlsplit

from autogen_core.tools import FunctionTool
from farlook import Farlook


def farlook_search(query: str, max_results: int = 3) -> list[dict[str, str]]:
    return [
        {"title": row["title"], "url": row["url"]}
        for row in _search(query, max_results)
    ]


def farlook_extract(url: str) -> str:
    return _excerpt(url)


search = FunctionTool(farlook_search, description="Find public sources by topic.")
extract = FunctionTool(farlook_extract, description="Read a public Markdown excerpt.")


def _web():
    return Farlook(os.environ["FARLOOK_API_KEY"], "https://farlook.dev")


def _search(query: str, max_results: int = 3):
    if not query.strip():
        raise ValueError("A public query is required")
    if type(max_results) is not int or not 1 <= max_results <= 10:
        raise ValueError("max_results must be an integer from 1 to 10")
    return _web().search(query.strip(), max_results=max_results)["results"]


def _extract(url: str):
    url = _public_url(url)
    return _web().extract(url, formats=["markdown"])["data"]


def _excerpt(url: str) -> str:
    pages = _extract(url)
    return pages[0]["content"]["markdown"][:1500] if pages else ""


def _public_url(url: str) -> str:
    value = url.strip()
    parsed = urlsplit(value)
    if (
        parsed.scheme not in ("https", "http")
        or not parsed.hostname
        or parsed.username is not None
    ):
        raise ValueError("Use a public HTTP(S) URL without credentials")
    return value


def _cutoff(value: str):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Use a YYYY-MM-DD date")
    return date.fromisoformat(value)


def _timeline(url: str) -> list[str]:
    url = _public_url(url)
    return _web().rewind(url, formats=["timeline"])["timeline"]


def _compare(url: str, start: str, end: str) -> dict[str, str]:
    url = _public_url(url)
    if _cutoff(start) >= _cutoff(end):
        raise ValueError("The second cutoff must be later than the first")
    page = _web().rewind(url, snapshot_as_of=start, compare_as_of=end, formats=["diff"])
    return {key: page[key] for key in ("url", "from", "to", "diff")}


def farlook_timeline(url: str) -> list[str]:
    return _timeline(url)


def farlook_compare(url: str, start: str, end: str) -> dict[str, str]:
    return _compare(url, start, end)


timeline = FunctionTool(
    farlook_timeline, description="List archived capture times for a public URL."
)
compare = FunctionTool(
    farlook_compare, description="Compare archived versions at YYYY-MM-DD UTC cutoffs."
)

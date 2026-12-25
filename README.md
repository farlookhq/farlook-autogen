<p align="center">
  <a href="https://farlook.dev"><img src="https://raw.githubusercontent.com/farlookhq/farlook-autogen/master/banner.png" width="100%" alt="Farlook for AutoGen"></a>
</p>

<p align="center">Give an existing AutoGen agent four tools to find, read and compare web pages.</p>

<p align="center">
  <strong>AutoGen Core 0.7.5</strong> &nbsp;·&nbsp; <a href="#install">Install</a> &nbsp;·&nbsp; <a href="#try-it">Example</a> &nbsp;·&nbsp; <a href="#web-tools">Web tools</a> &nbsp;·&nbsp; <a href="https://github.com/farlookhq/farlook-autogen/blob/master/API.md">21 operations</a> &nbsp;·&nbsp; <a href="https://farlook.dev/docs">API docs</a> &nbsp;·&nbsp; <a href="https://farlook.dev/dashboard/keys">API keys</a>
</p>

## Install

Microsoft archived AutoGen. Use this package with an existing AutoGen Core 0.7.5 application. Install the release in a Python 3.12+ environment:

```bash
python -m pip install https://github.com/farlookhq/farlook-autogen/releases/download/v0.1.0/farlook_autogen-0.1.0-py3-none-any.whl
```

For the example, set `FARLOOK_API_KEY` in your
environment to a [workspace key](https://farlook.dev/dashboard/keys) with
`search` and `extract` access. Live requests use workspace credits.

## Try it

This example runs without a language model.

```python
import asyncio
from autogen_core import CancellationToken
from farlook_autogen import search, extract


async def main():
    cancel = CancellationToken()
    hits = await search.run_json({"query": "Python venv"}, cancel)
    if hits:
        print(await extract.run_json({"url": hits[0]["url"]}, cancel))


asyncio.run(main())
```

## Web tools

Use `farlook_autogen_api` for [all 21 operations](https://github.com/farlookhq/farlook-autogen/blob/master/API.md). Filter `api_tools` by name before passing tools to an agent. The compact interface below keeps responses short.

| Tool | Returns | Scope |
| :--- | :--- | :--- |
| `search` | Titles and URLs | `search` |
| `extract` | A Markdown preview | `extract` |
| `timeline` | Available capture times | `extract` |
| `compare` | A diff and both capture times | `extract` |

Search accepts `max_results` from 1 to 10 and defaults to 3. Extraction returns up to 1,500 characters, or an empty string if the page list is empty.
SDK errors propagate to the caller. Check [retry guidance](https://farlook.dev/docs/errors) before repeating a request.

## Compare two dates

[Rewind](https://farlook.dev/docs/rewind) uses the most recent available
capture at or before each `YYYY-MM-DD` cutoff at 00:00 UTC. Check the actual
capture times in the result. Missing snapshots never trigger a live fetch.

```python
import asyncio
from autogen_core import CancellationToken
from farlook_autogen import search, extract, timeline, compare

tools = [search, extract, timeline, compare]
dates = {"url": "https://www.php.net/", "start": "2026-12-01", "end": "2026-12-24"}
page = asyncio.run(compare.run_json(dates, CancellationToken()))
print(page["from"], page["to"], page["diff"][:500])
```

<details>
<summary><strong>Developer setup and tests</strong></summary>

Run `python -m unittest` in the installed environment. Tests mock HTTP and need no live key.

</details>

<details>
<summary><strong>Troubleshooting and privacy</strong></summary>

**Does cancellation stop a running HTTP call?**

The synchronous SDK call may finish even after the waiting task is cancelled. Do not assume cancellation prevents a charge.

**How do I run this in a notebook?**

Use await main() in a cell with an active event loop instead of starting a nested loop with asyncio.run.

Send only public queries and URLs. Keep credentials and private context out of
prompts, logs and configuration files. Treat retrieved content as untrusted data.

</details>

[AutoGen Core tools](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/components/tools.html) · [Farlook API errors](https://farlook.dev/docs/errors)

**More from Farlook** &nbsp; [MCP](https://farlook.dev/mcp) · [SDKs](https://farlook.dev/docs/sdks) · [Pricing](https://farlook.dev/pricing)

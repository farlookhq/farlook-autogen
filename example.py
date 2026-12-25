import asyncio

from autogen_core import CancellationToken
from farlook_autogen import extract, search


async def main():
    cancel = CancellationToken()
    hits = await search.run_json({"query": "Python venv"}, cancel)
    if hits:
        print(await extract.run_json({"url": hits[0]["url"]}, cancel))


asyncio.run(main())

```python
import asyncio
from collections.abc import Awaitable, Callable
from typing import Any


async def gather_limited(
    funcs: list[Callable[[], Awaitable[Any]]],
    limit: int,
) -> list[Any]:
    if limit < 1:
        raise ValueError("limit must be >= 1")
    if not funcs:
        return []

    sem = asyncio.Semaphore(limit)

    async def run_one(fn: Callable[[], Awaitable[Any]]) -> Any:
        # Acquiring the semaphore caps concurrency at `limit`; a slot is
        # released the instant a call finishes, so the next waiter starts
        # immediately rather than in fixed batches.
        async with sem:
            return await fn()

    # Create all tasks up front; the semaphore gates how many actually run.
    tasks = [asyncio.ensure_future(run_one(fn)) for fn in funcs]
    try:
        # gather preserves input order and propagates the first exception.
        return await asyncio.gather(*tasks)
    except BaseException:
        # A call failed (or we were cancelled): stop everything.
        for task in tasks:
            task.cancel()
        # Drain cancellations so no task is left running and no exception
        # goes unretrieved, then re-raise the original error.
        await asyncio.gather(*tasks, return_exceptions=True)
        raise
```
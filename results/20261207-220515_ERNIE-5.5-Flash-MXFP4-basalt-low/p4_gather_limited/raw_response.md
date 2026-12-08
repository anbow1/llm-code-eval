```python
import asyncio


async def gather_limited(funcs, limit: int) -> list:
    if limit < 1:
        raise ValueError("limit must be at least 1")

    n = len(funcs)
    if n == 0:
        return []

    results = [None] * n
    queue = asyncio.Queue()
    for i in range(n):
        queue.put_nowait(i)

    first_exc = None
    stop = asyncio.Event()
    workers = []

    async def worker():
        nonlocal first_exc

        while not stop.is_set():
            try:
                i = queue.get_nowait()
            except asyncio.QueueEmpty:
                return

            if stop.is_set():
                return

            try:
                results[i] = await funcs[i]()
            except Exception as exc:
                if first_exc is None:
                    first_exc = exc
                stop.set()

                current = asyncio.current_task()
                for task in workers:
                    if task is not current:
                        task.cancel()
                return

    workers = [asyncio.create_task(worker()) for _ in range(min(limit, n))]

    try:
        await asyncio.gather(*workers, return_exceptions=True)
    finally:
        for task in workers:
            if not task.done():
                task.cancel()

    if first_exc is not None:
        raise first_exc

    return results
```
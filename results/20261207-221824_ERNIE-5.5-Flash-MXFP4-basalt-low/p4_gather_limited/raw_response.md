```python
import asyncio


async def gather_limited(funcs, limit: int) -> list:
    if limit < 1:
        raise ValueError("limit must be at least 1")

    n = len(funcs)
    if n == 0:
        return []

    results = [None] * n
    tasks = set()
    task_indices = {}
    next_index = 0
    first_exc = None
    stopped = False

    def on_done(task):
        nonlocal first_exc, stopped
        if stopped:
            return
        if task.cancelled():
            return

        exc = task.exception()
        if exc is not None:
            if first_exc is None:
                first_exc = exc
            stopped = True
            for t in tasks:
                if t is not task:
                    t.cancel()

    def start_one():
        nonlocal next_index
        idx = next_index
        next_index += 1
        task = asyncio.ensure_future(funcs[idx]())
        task_indices[task] = idx
        tasks.add(task)
        task.add_done_callback(on_done)
        return task

    try:
        while next_index < n and len(tasks) < limit:
            start_one()

        while tasks:
            if first_exc is not None:
                break

            done, _ = await asyncio.wait(
                tasks, return_when=asyncio.FIRST_COMPLETED
            )

            for task in done:
                tasks.discard(task)
                idx = task_indices.pop(task, None)

                if task.cancelled():
                    if first_exc is None:
                        first_exc = asyncio.CancelledError()
                        stopped = True
                    continue

                exc = task.exception()
                if exc is not None:
                    if first_exc is None:
                        first_exc = exc
                    stopped = True
                else:
                    if first_exc is None and idx is not None:
                        results[idx] = task.result()

            if first_exc is not None:
                break

            while next_index < n and len(tasks) < limit:
                start_one()

        if first_exc is not None:
            for t in list(tasks):
                t.cancel()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            raise first_exc

        return results

    except BaseException:
        for t in list(tasks):
            t.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        raise
```
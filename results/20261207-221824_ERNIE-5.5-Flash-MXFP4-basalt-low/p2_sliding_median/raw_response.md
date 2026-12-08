```python
from heapq import heappush, heappop


def sliding_median(nums: list[float], k: int) -> list[float]:
    n = len(nums)
    if k < 1 or k > n:
        raise ValueError("k must satisfy 1 <= k <= len(nums)")

    low = []       # max-heap via negated values
    high = []      # min-heap
    delayed = {}   # lazy deletions
    low_size = 0
    high_size = 0

    def prune(heap: list[float], is_max: bool) -> None:
        while heap:
            value = -heap[0] if is_max else heap[0]
            count = delayed.get(value, 0)
            if count:
                if count == 1:
                    del delayed[value]
                else:
                    delayed[value] = count - 1
                heappop(heap)
            else:
                break

    def balance() -> None:
        nonlocal low_size, high_size
        if low_size > high_size + 1:
            prune(low, True)
            value = -heappop(low)
            low_size -= 1
            heappush(high, value)
            high_size += 1
        elif low_size < high_size:
            prune(high, False)
            value = heappop(high)
            high_size -= 1
            heappush(low, -value)
            low_size += 1

    def add(value: float) -> None:
        nonlocal low_size, high_size
        prune(low, True)
        if not low or value <= -low[0]:
            heappush(low, -value)
            low_size += 1
        else:
            heappush(high, value)
            high_size += 1
        balance()

    def remove(value: float) -> None:
        nonlocal low_size, high_size
        delayed[value] = delayed.get(value, 0) + 1

        if low_size == 0:
            high_size -= 1
            if high and value == high[0]:
                prune(high, False)
        elif high_size == 0:
            low_size -= 1
            if value == -low[0]:
                prune(low, True)
        else:
            prune(low, True)
            if value <= -low[0]:
                low_size -= 1
                if value == -low[0]:
                    prune(low, True)
            else:
                high_size -= 1
                if high and value == high[0]:
                    prune(high, False)

    def current_median() -> float:
        prune(low, True)
        prune(high, False)
        if k & 1:
            return float(-low[0])
        return (-low[0] + high[0]) / 2.0

    for i in range(k):
        add(nums[i])

    result = [current_median()]

    for i in range(k, n):
        remove(nums[i - k])
        add(nums[i])
        result.append(current_median())

    return result
```
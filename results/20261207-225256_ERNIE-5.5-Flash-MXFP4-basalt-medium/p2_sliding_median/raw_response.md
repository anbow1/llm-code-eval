```python
import heapq
from bisect import bisect_left, insort


def sliding_median(nums: list[float], k: int) -> list[float]:
    n = len(nums)
    if k < 1 or k > n:
        raise ValueError("k must be between 1 and len(nums)")

    if k == 1:
        return [float(x) for x in nums]

    # For small windows, a sorted list is very fast because insertion/deletion
    # are performed by C-level memmove operations.
    if k <= 2048:
        window = sorted(nums[:k])
        result = []

        if k & 1:
            result.append(float(window[k // 2]))
        else:
            result.append((window[k // 2 - 1] + window[k // 2]) / 2.0)

        for i in range(k, n):
            old = nums[i - k]
            idx = bisect_left(window, old)
            window.pop(idx)
            insort(window, nums[i])

            if k & 1:
                result.append(float(window[k // 2]))
            else:
                result.append((window[k // 2 - 1] + window[k // 2]) / 2.0)

        return result

    # For larger windows, use two heaps with lazy deletion.
    low = []   # max-heap of (-value, index)
    high = []  # min-heap of (value, index)

    deleted = bytearray(n)
    side = bytearray(n)  # 0 -> low, 1 -> high

    low_size = 0
    high_size = 0
    result = []

    push = heapq.heappush
    pop = heapq.heappop

    for i, x in enumerate(nums):
        if i >= k:
            j = i - k
            deleted[j] = 1
            if side[j] == 0:
                low_size -= 1
            else:
                high_size -= 1

        if low_size:
            while low and deleted[low[0][1]]:
                pop(low)

        if low_size == 0 or x <= -low[0][0]:
            push(low, (-x, i))
            side[i] = 0
            low_size += 1
        else:
            push(high, (x, i))
            side[i] = 1
            high_size += 1

        if low_size > high_size + 1:
            while low and deleted[low[0][1]]:
                pop(low)
            neg_value, idx = pop(low)
            low_size -= 1
            side[idx] = 1
            push(high, (-neg_value, idx))
            high_size += 1
        elif high_size > low_size:
            while high and deleted[high[0][1]]:
                pop(high)
            value, idx = pop(high)
            high_size -= 1
            side[idx] = 0
            push(low, (-value, idx))
            low_size += 1

        if i >= k - 1:
            while low and deleted[low[0][1]]:
                pop(low)

            if k & 1:
                result.append(float(-low[0][0]))
            else:
                while high and deleted[high[0][1]]:
                    pop(high)
                result.append((-low[0][0] + high[0][0]) / 2.0)

    return result
```
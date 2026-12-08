```python
import heapq


def sliding_median(nums: list[float], k: int) -> list[float]:
    n = len(nums)
    if k < 1 or k > n:
        raise ValueError("k must be between 1 and len(nums)")

    small = []  # max-heap: (-value, index)
    large = []  # min-heap: (value, index)
    active = [False] * n
    side = [0] * n  # 0 = small, 1 = large

    small_size = 0
    large_size = 0
    result = []

    push = heapq.heappush
    pop = heapq.heappop

    for i in range(n):
        if i >= k:
            old = i - k
            active[old] = False
            if side[old] == 0:
                small_size -= 1
            else:
                large_size -= 1

        active[i] = True
        x = nums[i]

        while small and not active[small[0][1]]:
            pop(small)

        if not small:
            while large and not active[large[0][1]]:
                pop(large)

            if large and x > large[0][0]:
                push(large, (x, i))
                side[i] = 1
                large_size += 1
            else:
                push(small, (-x, i))
                side[i] = 0
                small_size += 1
        else:
            if x <= -small[0][0]:
                push(small, (-x, i))
                side[i] = 0
                small_size += 1
            else:
                push(large, (x, i))
                side[i] = 1
                large_size += 1

        while small_size > large_size + 1:
            while small and not active[small[0][1]]:
                pop(small)

            neg, idx = pop(small)
            push(large, (-neg, idx))
            side[idx] = 1
            small_size -= 1
            large_size += 1

        while large_size > small_size:
            while large and not active[large[0][1]]:
                pop(large)

            val, idx = pop(large)
            push(small, (-val, idx))
            side[idx] = 0
            large_size -= 1
            small_size += 1

        if i >= k - 1:
            while small and not active[small[0][1]]:
                pop(small)
            while large and not active[large[0][1]]:
                pop(large)

            if k & 1:
                result.append(float(-small[0][0]))
            else:
                result.append((-small[0][0] + large[0][0]) / 2.0)

    return result
```
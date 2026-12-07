```python
from array import array


def diff_lines(a: list[str], b: list[str]) -> list[tuple[str, str]]:
    """Return a shortest edit script (Myers' O((N+M)*D) algorithm)."""
    n, m = len(a), len(b)

    # A common prefix/suffix is always part of some minimal script: strip it.
    p = 0
    while p < n and p < m and a[p] == b[p]:
        p += 1
    s = 0
    while s < n - p and s < m - p and a[n - 1 - s] == b[m - 1 - s]:
        s += 1

    script = [("=", line) for line in a[:p]]
    script.extend(_myers(a[p:n - s], b[p:m - s]))
    script.extend(("=", line) for line in a[n - s:])
    return script


def _myers(a: list[str], b: list[str]) -> list[tuple[str, str]]:
    n, m = len(a), len(b)
    if n == 0:
        return [("+", line) for line in b]
    if m == 0:
        return [("-", line) for line in a]

    maxd = n + m
    off = maxd
    v = [0] * (2 * maxd + 1)          # v[k + off] = furthest x on diagonal k
    trace: list[array] = []

    for d in range(maxd + 1):
        trace.append(array("i", v))   # snapshot of V_{d-1}
        i = off - d
        k = -d
        while k <= d:
            if k == -d or (k != d and v[i - 1] < v[i + 1]):
                x = v[i + 1]          # down  (insertion from b)
            else:
                x = v[i - 1] + 1      # right (deletion from a)
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            v[i] = x
            if x >= n and y >= m:
                return _backtrack(trace, a, b, off, d)
            k += 2
            i += 2

    return []  # unreachable


def _backtrack(trace, a, b, off, d_end):
    x, y = len(a), len(b)
    rev: list[tuple[str, str]] = []

    for d in range(d_end, -1, -1):
        v = trace[d]
        k = x - y
        i = k + off
        if k == -d or (k != d and v[i - 1] < v[i + 1]):
            prev_k = k + 1
        else:
            prev_k = k - 1
        prev_x = v[prev_k + off]
        prev_y = prev_x - prev_k

        while x > prev_x and y > prev_y:
            rev.append(("=", a[x - 1]))
            x -= 1
            y -= 1

        if d > 0:
            if x == prev_x:
                rev.append(("+", b[y - 1]))
                y -= 1
            else:
                rev.append(("-", a[x - 1]))
                x -= 1

    rev.reverse()
    return rev
```
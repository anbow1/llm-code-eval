```python
"""IntervalSet: stores a set of real numbers as disjoint half-open intervals [lo, hi).

Internally the intervals live in a list of small sorted blocks (sqrt-style
decomposition), so:
  * contains()          -> O(log n)
  * add() / remove()    -> O(sqrt(n)) expected, tiny constants
  * intervals()         -> O(n), already sorted, disjoint and merged
"""

from bisect import bisect_left, bisect_right
from math import fsum

_INF = float("inf")
_TARGET = 128  # desired block size


class IntervalSet:
    __slots__ = ("_blocks", "_count")

    def __init__(self, intervals=()):
        self._blocks = []   # list[list[tuple[float, float]]], globally ordered
        self._count = 0
        for lo, hi in intervals:
            self.add(lo, hi)

    # ------------------------------------------------------------------ #
    # internals
    # ------------------------------------------------------------------ #
    def _locate(self, x):
        """Return (block_index, index_within_block) for the insertion point of x."""
        blocks = self._blocks
        lo, hi = 0, len(blocks)
        while lo < hi:
            mid = (lo + hi) // 2
            b = blocks[mid]
            if x < b[0][0]:
                hi = mid
            elif x > b[-1][1]:
                lo = mid + 1
            else:
                return mid, bisect_left(b, (x,))
        return lo, 0

    def _insert_pos(self, x):
        """Like _locate, but always a usable (block, index) pair."""
        bi, i = self._locate(x)
        n = len(self._blocks)
        if bi >= n:
            if n == 0:
                return 0, 0
            return n - 1, len(self._blocks[-1])
        return bi, i

    @staticmethod
    def _chunk(block):
        """Split (or keep) a block so that block sizes stay near _TARGET."""
        n = len(block)
        if n == 0:
            return []
        if n <= 2 * _TARGET:
            return [block]
        nchunks = (n + _TARGET - 1) // _TARGET
        size = (n + nchunks - 1) // nchunks
        return [block[k:k + size] for k in range(0, n, size)]

    def _merge_region(self, start, end):
        """Merge neighbouring blocks in [start, end) that are small."""
        if end - start < 2:
            return
        blocks = self._blocks
        out, buf, cnt = [], [], 0
        for k in range(start, end):
            b = blocks[k]
            if buf and cnt + len(b) > _TARGET:
                out.append(buf)
                buf, cnt = [], 0
            buf.extend(b)
            cnt += len(b)
        if buf:
            out.append(buf)
        blocks[start:end] = out

    def _splice(self, s_bi, s_i, e_bi, e_i, items):
        """Replace the interval run [(s_bi,s_i), (e_bi,e_i)) with `items`."""
        blocks = self._blocks
        if not blocks:
            blocks.extend(self._chunk(list(items)))
            self._count += len(items)
            return

        first = blocks[s_bi]
        head = first[:s_i]
        removed = len(first) - s_i

        if s_bi == e_bi:
            tail = first[e_i:]
            removed -= len(first) - e_i
            replacement = self._chunk(head + list(items) + tail)
            blocks[s_bi:s_bi + 1] = replacement
            end = s_bi + len(replacement)
        else:
            tail = blocks[e_bi][e_i:]
            removed += e_i
            for k in range(s_bi + 1, e_bi):
                removed += len(blocks[k])
            middle = blocks[s_bi + 1:e_bi]
            replacement = (self._chunk(head + list(items))
                           + middle
                           + self._chunk(tail))
            blocks[s_bi:e_bi + 1] = replacement
            end = s_bi + len(replacement)

        self._count += len(items) - removed
        self._merge_region(max(0, s_bi - 1), end)

    # ------------------------------------------------------------------ #
    # public API
    # ------------------------------------------------------------------ #
    def add(self, lo, hi):
        """Add [lo, hi). No-op if lo >= hi."""
        if not lo < hi:
            return
        blocks = self._blocks
        bi, i = self._insert_pos(lo)
        cur_lo, cur_hi = lo, hi
        s_bi, s_i = bi, i

        # merge with the predecessor if it touches/overlaps
        if i > 0:
            p_lo, p_hi = blocks[bi][i - 1]
            if p_hi >= cur_lo:
                cur_lo = p_lo
                if p_hi > cur_hi:
                    cur_hi = p_hi
                s_bi, s_i = bi, i - 1
        elif bi > 0:
            p_lo, p_hi = blocks[bi - 1][-1]
            if p_hi >= cur_lo:
                cur_lo = p_lo
                if p_hi > cur_hi:
                    cur_hi = p_hi
                s_bi, s_i = bi - 1, len(blocks[bi - 1]) - 1

        # absorb following intervals that touch/overlap
        e_bi, e_i = bi, i
        while e_bi < len(blocks):
            b = blocks[e_bi]
            if e_i >= len(b):
                e_bi += 1
                e_i = 0
                continue
            it_lo, it_hi = b[e_i]
            if it_lo > cur_hi:
                break
            if it_hi > cur_hi:
                cur_hi = it_hi
            e_i += 1

        self._splice(s_bi, s_i, e_bi, e_i, [(cur_lo, cur_hi)])

    def remove(self, lo, hi):
        """Remove [lo, hi), possibly splitting an interval. No-op if lo >= hi."""
        if not lo < hi:
            return
        blocks = self._blocks
        if not blocks:
            return
        bi, i = self._insert_pos(lo)

        # step back over an overlapping predecessor
        if i > 0:
            if blocks[bi][i - 1][1] > lo:
                i -= 1
        elif bi > 0:
            if blocks[bi - 1][-1][1] > lo:
                bi -= 1
                i = len(blocks[bi]) - 1

        s_bi, s_i = bi, i
        e_bi, e_i = bi, i
        pieces = []
        while e_bi < len(blocks):
            b = blocks[e_bi]
            if e_i >= len(b):
                e_bi += 1
                e_i = 0
                continue
            it_lo, it_hi = b[e_i]
            if it_lo >= hi:
                break
            if it_lo < lo:                       # keep the left part
                pieces.append((it_lo, lo))
            if it_hi > hi:                       # keep the right part
                pieces.append((hi, it_hi))
            e_i += 1

        if e_bi == s_bi and e_i == s_i:
            return
        self._splice(s_bi, s_i, e_bi, e_i, pieces)

    def contains(self, x):
        """O(log n) membership test."""
        bi, _ = self._locate(x)
        if bi >= len(self._blocks):
            return False
        b = self._blocks[bi]
        j = bisect_right(b, (x, _INF)) - 1
        return j >= 0 and b[j][0] <= x < b[j][1]

    __contains__ = contains

    def total_length(self):
        """Sum of all interval lengths."""
        return fsum(hi - lo for block in self._blocks for lo, hi in block)

    def intervals(self):
        """Sorted, disjoint, merged intervals as (lo, hi) tuples."""
        return [iv for block in self._blocks for iv in block]

    def __len__(self):
        return self._count

    def __iter__(self):
        for block in self._blocks:
            for iv in block:
                yield iv

    def __repr__(self):
        return f"IntervalSet({self.intervals()!r})"
```
We need to write a class IntervalSet using stdlib only. Need O(log n) contains, efficient add/remove. Use a sorted list of intervals with bisect for O(log n) contains, but add/remove need insertion which is O(n) — 60,000 adds is fine (60k^2/2 = 1.8e9 pointer moves... hmm, that's too slow? Actually list insertion of 60k elements into a list of 60k elements: memmove of pointers is fast, ~8 bytes each; 1.8e9 * 8 bytes = 14GB of memmove — that's maybe 1-2 seconds. Hmm, borderline but "well under 5 seconds" total. Actually average insertion shifts n/2 = 30000 pointers = 240KB memmove, times 60000 = 14.4 GB. memmove at ~10GB/s → 1.5s. Plus overhead. Hmm risky.

Alternative: use a balanced BST implemented with... stdlib only. We could implement a treap or a sorted list with blocks (sqrt decomposition) to make insertion O(sqrt n). Or use `bisect.insort` on a list — simple.

Better: implement a block-based sorted list (list of lists) with O(sqrt n) insertion and O(log n) search. That's clean and fast.

Actually simplest robust: maintain a sorted list of disjoint intervals, use bisect for contains (O(log n)), and for add/remove use bisect + list insert/delete. To be safe about performance, use a two-level structure: blocks of size ~sqrt.

Let me think about correctness carefully with merging touching intervals.

Representation: `self._starts` list of lo values, `self._ends` parallel list? For block decomposition, keep `self._blocks`: list of lists of (lo, hi) tuples, each block sorted and non-overlapping, and blocks sorted overall. Flatten for intervals().

Hmm, complexity. Let me consider a simpler approach: a treap (randomized BST) keyed by lo, storing intervals. Insert/delete O(log n) expected. contains O(log n). In-order traversal gives sorted intervals. Merging touching intervals on add. That's more code but robust performance.

Alternatively use a skip list. Treap is fine.

But careful: merging requires finding predecessor and successor — doable in treap.

Let me weigh: block decomposition is simpler to get right and gives deterministic O(sqrt n) with small constant. 60k inserts with block size ~ 256: each insert shifts at most 256 elements within a block plus block list insert (number of blocks ~ 60000/256 = 234, memmove trivial). Very fast. Contains: binary search over blocks (234) then within block (8) → ~16 comparisons. 200k contains → 3.2M comparisons, fast.

I'll go with block decomposition.

Design:

```python
import bisect
import math

class IntervalSet:
    __slots__ = ("_blocks", "_block_size", "_count")
```

Each block: list of (lo, hi) tuples, sorted by lo, disjoint, non-touching (i.e., hi < next lo strictly, since touching merged). Invariant: within block and across blocks, intervals are separated: prev.hi < next.lo.

Block size target: adaptive. Use fixed target like 200? Number of blocks grows; binary search over blocks is log2(300) ~ 9. Fine. Let's set target = 256.

Operations:

`_find_block(lo)`: returns index of block whose range could contain lo. Use bisect on a cached list of block first-starts? Maintaining a separate key list adds complexity. Instead do binary search manually over blocks comparing block[0][0] and block[-1][1].

Simple: 
```python
def _locate(self, x):
    # returns (bi, i) such that x would be inserted at position i in block bi
    blocks = self._blocks
    lo, hi = 0, len(blocks)
    while lo < hi:
        mid = (lo+hi)//2
        b = blocks[mid]
        if x < b[0][0]:
            hi = mid
        elif x > b[-1][1]:  # x beyond block end
            lo = mid+1
        else:
            # within block range
            i = bisect.bisect_left(b, (x,))  # compare tuples: (x,) < (x,hi)
            return mid, i
    return lo, None  # not found; insertion block index
```

Hmm careful with tuple comparison: bisect on list of tuples with key (x,) works since (x,) < (x, hi) and (x,) > (x-eps...). Actually for finding leftmost position where lo >= x: bisect_left(b, (x,)) gives first index with b[i] >= (x,) i.e. b[i][0] >= x. Good. And bisect_right(b, (x, inf))... we can use (x, math.inf) but hi could be inf? Bounds are ints/floats, could be float('inf')? Possibly. Use a sentinel approach: bisect_right with (x, _INF) where _INF = float('inf') — if hi == inf, then (x, inf) <= (x, inf) so bisect_right puts after it. Fine, that works even with inf.

contains(x): locate block; if found block, i = bisect_right(b, (x, inf)) - 1; check i>=0 and b[i][0] <= x < b[i][1].

Actually simpler: i = bisect_left(b, (x,)) ; then check i < len(b) and b[i][0] == x? No — x may be inside interval whose lo < x. So: i = bisect_right(b, (x, inf)) - 1 → last interval with lo <= x. Then check x < b[i][1].

add(lo, hi):
- if not lo < hi: return
- Find insertion point. Then merge with neighbors.

Implementation approach: gather the affected range of blocks, merge, rebuild.

Let me write add:

```python
def add(self, lo, hi):
    if not lo < hi: return
    blocks = self._blocks
    bi, i = self._locate(lo)  # i None if bi == len(blocks)
    ...
```

Maybe simpler: implement add by finding the leftmost interval that could overlap: index of first interval with hi >= lo... Let's do a flat-index approach with block-local ops.

Alternative simpler implementation: keep blocks, and for add:
1. locate block index bi where lo belongs (position i).
2. Collect list `new = [(lo,hi)]`, then check predecessor (block bi, i-1) and successor chain, merging while overlapping/touching.
3. Rebuild affected blocks.

To keep code manageable, I'll implement helper `_iter_from(bi, i)` that yields (bi, idx, interval) in order, and a rebuild that removes consumed intervals.

Let me write it concretely.

```python
def add(self, lo, hi):
    if not lo < hi:
        return
    blocks = self._blocks
    bi, i = self._locate(lo)
    # start with the new interval
    cur_lo, cur_hi = lo, hi
    # merge with predecessor
    if bi is not None and i is not None and i > 0:
        p_lo, p_hi = blocks[bi][i-1]
        if p_hi >= cur_lo:
            cur_lo = p_lo
            cur_hi = max(cur_hi, p_hi)
            i -= 1
            # remove predecessor later
            start_bi, start_i = bi, i
        else:
            start_bi, start_i = bi, i+1  # insert after predecessor
    ...
```

This is getting messy. Cleaner: two-phase — first compute merged interval and the set of intervals to delete, then perform deletion and insertion.

Phase 1: find range of existing intervals that intersect [lo,hi) or touch it.
- Use `_locate(lo)` → (bi, i) insertion position for lo (i is None if bi==len(blocks), meaning append at end).
- Convert to global reasoning: predecessor is the interval just before insertion point; successor is at insertion point.
- If predecessor exists and pred.hi >= lo: merged_lo = pred.lo, and we must delete pred; else merged_lo = lo.
- Then scan forward from insertion point while interval.lo <= merged_hi (touching: interval.lo <= cur_hi means merge; because half-open, [1,3)+[3,5) merge; if interval.lo > cur_hi, stop). Update cur_hi = max(cur_hi, interval.hi), delete interval.

Then delete all collected intervals and insert merged.

Deletion of a contiguous run of intervals across blocks: I'll collect (bi, idx) pairs, then rebuild blocks. Simpler: collect the merged interval and then rebuild the affected blocks from scratch by filtering.

Implementation: gather list of blocks touched: from start block to end block. For each touched block, keep intervals not in delete set. Then insert merged into the first touched block (or a new block) at right position, then re-split blocks that are too big / merge blocks that are too small.

Let me write a generic `_replace(start_bi, start_i, end_bi, end_i, new_items)` where new_items is a list of intervals to insert at that position (in order). It rebuilds the affected blocks.

Simplify: represent the "delete range" as global (block, index) start and end (exclusive). Then:

```python
def _splice(self, s_bi, s_i, e_bi, e_i, items):
    blocks = self._blocks
    first = blocks[s_bi]
    last = blocks[e_bi]
    if s_bi == e_bi:
        newblock = first[:s_i] + items + first[e_i:]
        blocks[s_bi:s_bi+1] = self._split(newblock)
    else:
        head = first[:s_i] + items   # items go at start of first block region
        tail = last[e_i:]
        middle = blocks[s_bi+1:e_bi]
        newblocks = self._split(head) + middle + self._split(tail)  # careful: head may be empty
        blocks[s_bi:e_bi+1] = newblocks
    self._count += len(items) - (e_bi - s_bi ... )
```

Hmm, count tracking: number of intervals. Compute delta = len(items) - number_deleted. number_deleted = (len(first) - s_i) + sum(len(b) for b in middle) + e_i. Let me just compute.

Also `_split(block)`: if len(block) <= 2*target, return [block] (but if empty, return []). Else split into chunks of ~target.

Also need to handle empty blocks removal.

Let me define target block size adaptively: `self._target = 200`. Splitting: if len(block) > 2*target: split into ceil(len/target) chunks.

Merging small blocks: skip; blocks can be small, that's fine (just slightly slower). But could degrade if many tiny blocks — e.g., repeated removal. Blocks only shrink by removal. Number of blocks bounded by number of splits. Worst-case blocks could become many small ones. To be safe, merge adjacent blocks when combined length <= target. Let's add a `_rebalance` after splice that merges neighbors if small. Keep it simple: after splice, in the affected region, merge consecutive blocks while total <= target, and split blocks > 2*target.

Actually simpler robust approach: after each add/remove, do a local rebalance over blocks[s_bi-1 : e_bi+2].

Let me write `_rebalance(lo_idx, hi_idx)` operating on the block list range.

Hmm, I want to keep this readable but correct. Let me just write it.

```python
import bisect

_INF = float('inf')
_TARGET = 192

class IntervalSet:
    __slots__ = ('_blocks', '_count')

    def __init__(self, intervals=()):
        self._blocks = []
        self._count = 0
        for lo, hi in intervals:
            self.add(lo, hi)
```

Wait, __slots__ with default arg fine.

_locate(x) returns (bi, i):
```python
    def _locate(self, x):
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
                return mid, bisect.bisect_left(b, (x,))
        return lo, 0
```
Note: when x > b[-1][1] we go right; when x == b[-1][1] we search inside block, bisect_left gives index of first lo >= x, which is len(b) if none — correct insertion position at end of block. But is it globally correct? The next block's first lo > b[-1][1] = x... wait if x == b[-1][1], next block's lo > x so insertion at end of block b is correct. Good.

If x < b[0][0], go left; at the leftmost, lo=0, insert at 0. Correct.

Edge: x within [b[0][0], b[-1][1]] → bisect within block. Correct.

contains:
```python
    def contains(self, x):
        bi, i = self._locate(x)
        if bi >= len(self._blocks):
            return False
        b = self._blocks[bi]
        j = bisect.bisect_right(b, (x, _INF)) - 1
        return j >= 0 and b[j][0] <= x < b[j][1]
```
Wait if bi from _locate is a valid block containing-range, fine. But if x > all, bi == len(blocks) → False. If x < b[0][0] for the found block, then bisect_right-1 = -1 → False. Good. Actually we could reuse i: j = i-1 if b[i-1][0] <= x. Since i = bisect_left(b, (x,)) = first index with lo >= x. Then candidate is i-1 if i>0 and b[i-1][0] <= x (always true) → check x < b[i-1][1]. And if b[i][0] == x then i is the candidate. Let's just use bisect_right version for clarity; it's O(log block).

Hmm but careful: `(x, _INF)` with x possibly not comparable? ints/floats fine.

add:
```python
    def add(self, lo, hi):
        if not lo < hi:
            return
        blocks = self._blocks
        bi, i = self._locate(lo)
        n = len(blocks)
        # predecessor
        if bi < n and i > 0:
            p = blocks[bi][i-1]
        elif bi < n and i == 0 and bi > 0:
            p = blocks[bi-1][-1]
        elif bi >= n and blocks:
            p = blocks[-1][-1]
        else:
            p = None
```
Hmm _locate returns bi possibly == n with i=0. Let's normalize: if bi >= n: bi = n-1... messy. Better: make _locate always return a valid insertion point as (bi, i) with bi in [0, n], and handle bi==n by treating block index n-1 with i=len.

Let me instead write a helper that returns global insertion coordinates clamped:

```python
    def _insert_pos(self, x):
        bi, i = self._locate(x)
        if bi >= len(self._blocks):
            if not self._blocks:
                return 0, 0
            return len(self._blocks) - 1, len(self._blocks[-1])
        return bi, i
```

Then predecessor = (bi, i-1) if i>0 else (bi-1, len-1) if bi>0 else None. Successor = (bi, i) if bi < n and i < len(block) else (bi+1, 0) if bi+1 < n else None.

Then:
```python
        cur_lo, cur_hi = lo, hi
        s_bi, s_i = bi, i  # insertion point
        pred = ...
        if pred is not None:
            pb = blocks[pred_bi]; p = pb[pred_i]
            if p[1] >= cur_lo:
                cur_lo = p[0]
                if p[1] > cur_hi: cur_hi = p[1]
                s_bi, s_i = pred_bi, pred_i
        # now scan successors from (bi, i)
        e_bi, e_i = bi, i
        while True:
            if e_bi >= len(blocks): break
            b = blocks[e_bi]
            if e_i >= len(b):
                e_bi += 1; e_i = 0; continue
            it = b[e_i]
            if it[0] > cur_hi: break
            if it[1] > cur_hi: cur_hi = it[1]
            e_i += 1
        # delete [s_bi,s_i) .. [e_bi,e_i) and insert (cur_lo,cur_hi)
```
Note the successor scan starts at (bi,i) which is after the predecessor if merged — but if predecessor merged, s = pred position, and the scan from (bi,i) is still correct since pred is before. Good. Also if pred merged and pred was at (bi-1, last), then (bi,i) with i=0 → successor scan starts at bi,0. correct.

Edge: if pred merged and i==0 and bi>0, then s=(bi-1, len-1) and e starts at (bi,0). Good.

Then `_splice(s_bi, s_i, e_bi, e_i, [(cur_lo, cur_hi)])`.

_count delta: deleted = count of intervals in [s, e), added 1.

remove:
```python
    def remove(self, lo, hi):
        if not lo < hi: return
        # find first interval with hi > lo  (i.e., overlapping)
        bi, i = self._insert_pos(lo)
        # step back to include predecessor if it overlaps
        if i == 0 and bi > 0:
            pb = blocks[bi-1]
            if pb[-1][1] > lo:
                bi, i = bi-1, len(pb)-1
        # now iterate
        items = []
        s_bi, s_i = bi, i
        e_bi, e_i = bi, i
        while e_bi < len(blocks):
            b = blocks[e_bi]
            if e_i >= len(b): e_bi += 1; e_i = 0; continue
            it = b[e_i]
            if it[0] >= hi: break
            # overlap
            if it[0] < lo:
                items.append((it[0], min(lo, it[1])))  # left piece; it[1] > lo guaranteed
            if it[1] > hi:
                items.append((max(hi, it[0]), it[1]))
            e_i += 1
        splice with items
```
Careful: `it[0] < lo` and overlap means it[1] > lo, so left piece (it[0], lo) valid nonempty. Right piece if it[1] > hi: (max(hi,it[0]), it[1]) — since it[0] < hi (overlap condition it[0] < hi), max = hi, so (hi, it[1]) nonempty. Good. But if it[0] >= lo and it[1] > hi: only right piece (hi, it[1]). Good.

Also need: predecessor check when i>0: predecessor is b[i-1]; if its hi > lo it overlaps and must be included. My code only steps back when i==0. Fix: check predecessor generally.

Let me restructure: after computing (bi,i) insertion pos for lo:
```python
        if i > 0:
            if blocks[bi][i-1][1] > lo: i -= 1
        elif bi > 0:
            if blocks[bi-1][-1][1] > lo: bi -= 1; i = len(blocks[bi]) - 1
```
Good.

Similarly for add, predecessor handled generally (already is).

Now _splice:

```python
    def _splice(self, s_bi, s_i, e_bi, e_i, items):
        blocks = self._blocks
        removed = 0
        first = blocks[s_bi]
        removed += len(first) - s_i
        head = first[:s_i]
        if s_bi == e_bi:
            last = first
            tail = first[e_i:]
            removed -= len(first) - e_i
            newblocks = [head + items + tail]  # may be empty
        else:
            tail = blocks[e_bi][e_i:]
            removed += e_i
            for k in range(s_bi+1, e_bi):
                removed += len(blocks[k])
            newblocks = [head + items] + ... 
```
Hmm need middle blocks preserved. Let me write:

```python
        if s_bi == e_bi:
            merged = head + items + first[e_i:]
            replacement = self._chunk(merged)
            blocks[s_bi:s_bi+1] = replacement
        else:
            middle = blocks[s_bi+1:e_bi]
            left = self._chunk(head + items)
            right = self._chunk(blocks[e_bi][e_i:])
            blocks[s_bi:e_bi+1] = left + middle + right
```
where `_chunk(block)` returns [] if empty, [block] if len<=2*target, else split into pieces of size ~ceil.

But `head + items` — items should be inserted at the position; since head intervals all have lo < items lo... yes because items is the merged interval starting at cur_lo <= lo and head intervals end before cur_lo (non-touching invariant). Fine.

Empty block cleanup: _chunk([]) → []. And in the s_bi==e_bi case, if merged empty, blocks entry removed. Good.

Then rebalance neighbors: after splice, blocks that are tiny remain; also blocks may exceed 2*target handled by chunk. Let's also merge adjacent small blocks in the affected region. I'll implement `_rebalance(s_bi, e_bi)` after splice that works on the new list indices — need care since indices shift. Simpler: do rebalance inside _splice by handling left/right chunk merging with neighbors:

Actually, small blocks are only a performance concern, not correctness. Blocks shrink only via remove. Worst case: many removes could produce many small blocks → _locate still O(log #blocks) and block scans short. Number of blocks bounded by O(n) but practically fine. I'll add a light merge: after computing left and right chunks, if left's last block and right's first block are both small, merge. Meh — I'll add a simple pass: merge consecutive blocks whose combined len <= target within the replaced region.

Let me implement `_chunk` to also merge with a provided neighbor... Overengineering. I'll do a `_merge_small(start, end)` after splice using index adjustment:

In s_bi==e_bi case, region replaced [s_bi, s_bi+1) by `replacement` (len r). Then merge blocks from max(0, s_bi-1) to s_bi+r.
In other case, replaced [s_bi, e_bi+1) by `newblocks` (len r). Merge from max(0,s_bi-1) to s_bi+r.

Then merging: iterate, accumulate into a buffer while total length <= target, flush. But careful not to merge across the whole list — bounded region, fine.

I'll write:
```python
    def _merge_region(self, start, end):
        blocks = self._blocks
        out = []
        buf = []
        cnt = 0
        for k in range(start, end):
            b = blocks[k]
            if cnt + len(b) > _TARGET and buf:
                out.append(buf); buf = []; cnt = 0
            buf.extend(b); cnt += len(b)
        if buf: out.append(buf)
        blocks[start:end] = out
```
Hmm this merges even large blocks together if a single block > target: `cnt+len(b) > target and buf` → flush buf, then buf = b (large). Then next block triggers flush. OK.

But careful: merging blocks preserves global sortedness since blocks are contiguous in order. Yes.

Only call merge region when the region has >1 block, and only if it reduces count. It's fine.

Actually let's just call it always; cost O(region size) small.

Hmm, but _TARGET merge could merge two blocks each of size target/2+1 → fine.

Now `intervals()`: flatten. `total_length()`: sum. `__len__`: self._count.

Also maybe add `__contains__`, `__repr__`, `copy`? Not required but harmless. Keep minimal-ish but nice.

Count tracking: in _splice compute removed correctly.

Let me recompute removed in the else branch:
removed = (len(first) - s_i) + sum(len(blocks[k]) for k in s_bi+1..e_bi-1) + e_i. Yes as coded.

Then self._count += len(items) - removed.

Now verify add merging with touching: [1,3) exists, add(3,5): lo=3,hi=5. insertion pos for 3: block containing range... pred = [1,3) with hi=3 >= lo=3 → merge → cur=(1,5), s=pred pos. successors from (bi,i): the interval at insertion point has lo >= 3; if lo == 3? no, only [1,3). Next interval lo > 3 = cur_hi? if lo>5 break; if lo<=5 merge. Good → [(1,5)].

contains with float('inf') sentinel in bisect_right: b entries (lo,hi) with hi possibly inf; (x, inf) vs (lo, inf): compares lo first. fine.

Potential issue: comparing int and float fine.

_locate uses `x > b[-1][1]` — if x is NaN, weird, ignore.

Also `_insert_pos` when blocks empty returns (0,0); add then: pred None, s=(0,0), e loop: e_bi=0 >= len(blocks)=0 → break. splice(0,0,0,0,[(lo,hi)]) → s_bi==e_bi==0 but blocks[0] doesn't exist! Need guard in _splice: if not blocks: blocks.append(items) etc. Handle: in _splice, if s_bi == len(blocks) (i.e., appending at end with no block) — but _insert_pos clamps bi to n-1 with i=len, so s_bi < n whenever blocks nonempty. And blocks empty → s_bi=0=n. So add guard:

```python
        if not blocks:
            blocks.extend(self._chunk(list(items)))
            self._count += len(items)
            return
```

Good.

Also in remove, if blocks empty → return early (loop won't execute, but s_bi=0 and _splice with empty blocks → guarded).

Let me also double check _locate correctness for the case x equals b[0][0]: `x < b[0][0]` false; `x > b[-1][1]` false (assuming nonempty); bisect_left → 0. Good.

Now performance: contains 200k * ~ (log2 blocks + log2 block) ≈ 200k*~15 = 3M ops → fast.

add 60k: each does _locate (~15), splice with list slicing of ≤ ~2*target elements, chunk, merge region. Fast.

One concern: `_chunk` splitting creates new lists each add — allocation of ~200-element lists 60k times = fine.

Let me set _TARGET = 128 to keep slices small. Blocks count for 60k = ~470, log2 ~ 9. Fine.

Write final code.

Also `intervals()` returns list of tuples — blocks contain tuples already; flatten with list comprehension.

`total_length()`: sum(hi-lo). Use math.fsum? Keep simple sum; but for floats accuracy, math.fsum is nicer. Use math.fsum of generator.

Let me write the final code.

```python
"""IntervalSet: a set of real numbers stored as disjoint half-open intervals [lo, hi)."""

from bisect import bisect_left, bisect_right
from math import fsum

_INF = float("inf")
_TARGET = 128


class IntervalSet:
    __slots__ = ("_blocks", "_count")

    def __init__(self, intervals=()):
        self._blocks = []
        self._count = 0
        for lo, hi in intervals:
            self.add(lo, hi)

    # ---- internals ----
    def _locate(self, x):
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
        bi, i = self._locate(x)
        n = len(self._blocks)
        if bi >= n:
            if n == 0:
                return 0, 0
            return n - 1, len(self._blocks[-1])
        return bi, i

    @staticmethod
    def _chunk(block):
        n = len(block)
        if n == 0:
            return []
        if n <= 2 * _TARGET:
            return [block]
        step = (n + _TARGET - 1) // _TARGET
        return [block[k:k + step] for k in range(0, n, step)]
```

Careful: step computed so each chunk <= ~TARGET*... n=300, target=128 → step = ceil(300/128)=3 → 100 chunks of 3. That's too many small blocks! Bad. Should be: number of chunks = ceil(n / _TARGET) = 3, chunk size = ceil(n/3)=100. Let me do:

```python
        nchunks = (n + _TARGET - 1) // _TARGET
        size = (n + nchunks - 1) // nchunks
        return [block[k:k+size] for k in range(0, n, size)]
```
n=300 → nchunks=3, size=100 → 3 blocks. Good. n=257 → nchunks=3, size=86 → 3 blocks of 86,86,85. Good.

_merge_region as described.

_splice.

Then public methods.

Double-check `_merge_region` doesn't merge blocks that would exceed... it's fine.

One more: after `_splice`, indices for merge region: left region start = max(0, s_bi-1), end = s_bi + len(replacement). Compute replacement length before assignment.

Write final.

Also add `__contains__ = contains` style, `__repr__`, `__eq__`? Keep __contains__ and __repr__.

count check: len = number of intervals.

Final code below.
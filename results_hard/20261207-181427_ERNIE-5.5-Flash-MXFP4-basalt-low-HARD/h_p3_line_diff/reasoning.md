We need to write a diff_lines function implementing Myers O((N+M)D) algorithm, returning a shortest edit script as list of tuples.

Requirements:
- ("=", line), ("-", line), ("+", line)
- "=" and "-" in order give a; "=" and "+" give b.
- maximal number of "=" (LCS length), minimal script.
- Performance constraints.

Standard library only, no difflib.

Implement Myers with trace, then backtrack. For 20000 lines with 50 differences, D=100, so (N+M)*D = 40000*100 = 4M operations — fine. For completely different 1000 lines, D=2000, (N+M)*D = 2000*2000 = 4M — fine.

Memory: trace stores V arrays per D step; each V array size 2D+1. For D=2000, sum ~ 2*2000^2 = 8M ints — that's heavy in Python (each int object ~28 bytes → 200MB+). Hmm. Need care. Actually storing lists of ints: 8M references = 64MB plus int objects. Could be too much but maybe ok? Better: use array module ('i') for V snapshots to reduce memory. Or use the linear-space divide-and-conquer Myers (bisect) algorithm which uses O(N+M) space. But the bisect version is trickier to get right and produces a valid minimal script.

Alternative: store trace as list of arrays of ints using `array('i')`. For D=2000, total elements = sum_{d=0}^{2000} (2d+1) ≈ 2000^2 = 4M... wait sum_{d=0}^{D}(2d+1) = (D+1)^2 ≈ 4M for D=2000. Each array('i') element 4 bytes → 16MB. Fine.

Actually careful: V array indices range from -D..D, size 2D+1. Sum over d of (2d+1) = (D+1)^2 = ~4.0M for D=2000. 16MB with array('i'). Good.

But building arrays each step: creating array('i', ...) from list each iteration costs. 2000 iterations, each of size up to 4001 → total 4M element copies, fine.

Alternatively store only the V as list and convert... let's just use array.

Hmm, but backtracking needs V at each d. Standard approach:

```
def diff_lines(a, b):
    n, m = len(a), len(b)
    # Myers
    max_d = n + m
    offset = max_d
    v = array('i', [-1]) * (2*max_d+1)  # careful
    trace = []
    ...
```

Actually the classic implementation (from "The Myers diff algorithm" by James Coglan) uses v indexed with offset, initialized to 1 for v[1] = 0 etc.

Let me write it carefully.

Standard:

```
def myers(a, b):
    n, m = len(a), len(b)
    maxd = n + m
    v = [0] * (2*maxd + 1)  # index k+maxd
    trace = []
    for d in range(maxd+1):
        trace.append(v.copy())  # snapshot before processing d? 
        for k in range(-d, d+1, 2):
            if k == -d or (k != d and v[k-1+off] < v[k+1+off]):
                x = v[k+1+off]
            else:
                x = v[k-1+off] + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1; y += 1
            v[k+off] = x
            if x >= n and y >= m:
                return trace, d
```

Backtracking (Coglan's):

```
def backtrack(trace, a, b):
    x, y = len(a), len(b)
    result = []
    for d in range(len(trace)-1, -1, -1):
        v = trace[d]
        k = x - y
        if k == -d or (k != d and v[k-1] < v[k+1]):
            prev_k = k + 1
        else:
            prev_k = k - 1
        prev_x = v[prev_k]
        prev_y = prev_x - prev_k
        while x > prev_x and y > prev_y:
            result.append(("=", a[x-1])); x -= 1; y -= 1
        if d > 0:
            if x == prev_x:
                result.append(("+", b[y-1])); y -= 1
            else:
                result.append(("-", a[x-1])); x -= 1
    result.reverse()
    return result
```

Note trace[d] must be V *before* processing d, i.e., V after d-1 steps. In Coglan's Ruby version, trace << v.clone at the start of each d loop, and v is the array from previous iteration. Yes that matches: trace[d] = V_{d-1}. And the backtrack uses v = trace[d] which is V_{d-1}, and prev_k computed from that. Good.

Edge: d=0 case: trace[0] = V_{-1} initial all zeros. k = x-y = 0 (since after d=0 we consumed the common prefix, x-y=0). k == -d (0 == 0) → prev_k = 1. prev_x = v[1] = 0, prev_y = -1. Then while x>0 and y>-1: consume equals. Then d>0 false, done. Good.

Wait, but careful with initial v: all zeros, and v[1] should be 0. With offset indexing, v[k+off]. For d=0, k=0, k==-d so x = v[1+off] = 0. y = 0. Then snake. Good.

For the "completely different 1000 lines" case, D = 2000, and the trace has 2001 snapshots each of size 4001 → 8M ints in Python lists → too much memory maybe (~64MB refs + int objects; small ints cached up to 256, but x values up to 1000 are not cached... actually ints up to 256 cached; values up to 1000 create objects). Could be ~300MB. Risky. Use array('i') snapshots: 8M*4 = 32MB. Acceptable.

But converting v (list) to array each iteration: array('i', v) copies. Fine.

Actually we could keep v as array('i') throughout and use slice assignment for snapshot: trace.append(v[:]) — array slicing returns new array. That's efficient.

But indexing array is slightly slower than list. Performance: 4M operations for the worst case, fine.

Hmm, but for the 20000-line case with D=100: (N+M)*D = 40000*100 = 4M inner loop iterations plus snake comparisons. Under 2 seconds in Python? 4M iterations of a tight loop ~ 2-4 seconds maybe. Hmm, risky. Let's think: the inner loop body has a few operations. Python does roughly 10-30M simple ops/sec... A loop iteration with ~10 bytecodes → maybe 5M iterations/sec. 4M iterations → ~1s. Plus snake scanning: total snake work is bounded by O((N+M)*D) too but typically much less. Should be ok-ish. Let's optimize the inner loop.

Optimization: use local variables, avoid function calls. Use lists for v (faster) but store snapshots as array('i').

Actually there's a subtlety: v as list of size 2*maxd+1 = 40001 for the 20000 case; allocating that is fine. For 1000+1000, size 4001.

Let me write optimized:

```
def diff_lines(a, b):
    n = len(a); m = len(b)
    if n == 0:
        return [("+", line) for line in b]
    if m == 0:
        return [("-", line) for line in a]
    maxd = n + m
    off = maxd
    v = [0] * (2 * maxd + 1)
    trace = []
    ...
```

Wait for n==0 and m==0 both empty → returns [] fine.

Main loop:

```
    for d in range(maxd + 1):
        trace.append(array('i', v))  # snapshot V_{d-1}
        # iterate k
        ...
```

Hmm, snapshot before the k loop is V_{d-1}. Yes.

But array('i', v) for v of length 40001 each of 101 iterations = 4M element copies, fine.

Inner loop optimization: iterate k from -d to d step 2. Use index i = k + off.

```
        k = -d
        while k <= d:
            if k == -d or (k != d and v[i-1] < v[i+1]):
                x = v[i+1]
            else:
                x = v[i-1] + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1; y += 1
            v[i] = x
            if x >= n and y >= m:
                return _backtrack(trace, a, b, d)
            k += 2
            i += 2
```

Careful: i must be updated. Start i = k + off = -d + off.

Note: `y < m` check needed since y could exceed m? y = x - k; with x <= n and k >= -d... Standard implementations use `while x < n and y < m`. Yes.

Also potential y < 0? x >= 0 and k <= d, y = x-k could be negative if x < k. But x >= v[i-1]+1 >= ... hmm, standard algorithm guarantees 0<=y<=m. With v initialized to 0 and the recurrence, x >= max(0, ...). Let's trust standard.

Actually careful: for k = d, x = v[i-1]+1 where i-1 corresponds to k-1 = d-1 which was set in previous d iteration... For d=0, k=0, k==-d so x=v[i+1]=v[off+1]=0. Good.

Backtrack needs trace and d.

Now, is the returned script guaranteed minimal in terms of "=" count = LCS? Yes, Myers finds a shortest edit script, and number of "=" = (n+m-D)/2 which is LCS length.

Let me double check backtrack correctness with the trace convention.

trace[d] = V after d-1 iterations (V_0 = all zeros for d=0).

Backtrack from (x,y) = (n,m), d = D:
k = x - y.
In V_{d-1}, we need prev_k. The standard: if k == -d or (k != d and V_{d-1}[k-1] < V_{d-1}[k+1]) then prev_k = k+1 else prev_k = k-1.

Then prev_x = V_{d-1}[prev_k], prev_y = prev_x - prev_k.
Snake back while x > prev_x and y > prev_y: emit "=" a[x-1], x--, y--.
Then if d > 0: if x == prev_x: emit "+" b[y-1], y-- else emit "-" a[x-1], x--.

At the end x==0,y==0.

This is Coglan's algorithm; correct.

Edge: when d == 0 we skip the edit emission, and the snake loop consumes the rest. Good.

Now memory for trace in worst case: 2001 arrays of 4001 int32 = 32MB. OK.

But wait — for the 20000 case, maxd = 40000, v size 80001, and trace has 101 arrays of 80001 → 101*80001*4 = 32MB. Hmm, that's also 32MB. Acceptable but we could reduce by only snapshotting the needed range [-d, d]. Simpler: keep full. 32MB fine.

Actually, we could avoid storing full arrays by noting we only need indices in [-d,d]; but slicing arrays with offsets is messy. Keep it simple.

Time for array('i', v) conversion of 80001 elements × 101 = 8M — fine.

Hmm, but the 20000-line case: v list of 80001 zeros, and inner loop total iterations = sum over d of (d+1) ≈ 101*102/2 ≈ 5151 iterations only! Because D=100, not 40000. Right — the loop runs d from 0..D. So it's tiny. Great. The (N+M)*D bound: 40000*100 = 4M is the worst-case bound but actual is sum d ≈ D²/2 = 5000 plus snake work. Snake work is bounded by total path length ~ N+M per... actually total snake steps across all d,k is bounded by O((N+M)*D) worst case but typically small. Fine.

Worst case for time: completely different 1000 lines: D=2000, sum d ≈ 2M iterations, each with a comparison. ~2M iterations → under 1s. Good.

But careful: maxd = n+m = 2000, and the loop `for d in range(maxd+1)` will find solution at d=2000. Fine.

Another worst case: n=20000, m=20000 completely different → D=40000, sum d = 800M iterations — way too slow. But the requirement only says 1000 completely different. Still, we might add a fallback? Not needed. But maybe guard: if the lists are huge and D large... The spec only requires those two cases. I'll not over-engineer, but maybe add a small optimization: strip common prefix/suffix first? That helps typical cases and doesn't hurt. But careful with correctness — stripping common prefix and suffix is safe for minimal diff (there's always a minimal script that matches common prefix/suffix... yes, standard). But it complicates. Actually it's simple:

```
    # strip common prefix
    p = 0
    while p < n and p < m and a[p] == b[p]: p += 1
    # strip common suffix
    s = 0
    while s < n-p and s < m-p and a[n-1-s] == b[m-1-s]: s += 1
```

Then run Myers on a[p:n-s], b[p:m-s], and prepend/append equals. This is a valid optimization and preserves minimality (common prefix/suffix can always be part of some LCS — yes, standard result).

Hmm, but is it definitely safe? For LCS, if a[0]==b[0], there exists an LCS including that pair. Yes, standard. Similarly for suffix. And after stripping both, careful not to overlap. The conditions handle it.

I'll include it — it makes the 20000/50 case trivially fast.

Actually with prefix/suffix stripping, the 20000 with 50 differences: the differing region is small, D small. Great.

But worst case still 1000 completely different → no stripping, D=2000, 2M iterations. Fine.

Let me also consider using `array('i')` — need `from array import array`.

Potential issue: x values up to 20000 fit in int32. Fine.

Let me write the code.

```python
from array import array


def diff_lines(a: list[str], b: list[str]) -> list[tuple[str, str]]:
    n = len(a)
    m = len(b)

    # Strip common prefix and suffix; they can always be part of a minimal script.
    p = 0
    while p < n and p < m and a[p] == b[p]:
        p += 1
    s = 0
    while s < n - p and s < m - p and a[n - 1 - s] == b[m - 1 - s]:
        s += 1

    mid = _myers(a[p:n - s], b[p:m - s])

    out = [("=", line) for line in a[:p]]
    out.extend(mid)
    out.extend(("=", line) for line in a[n - s:] if s)
    return out
```

Careful: `a[n-s:]` when s==0 gives a[n:] = [] fine, so no need for the `if s`. Just `a[n-s:]`.

_myms:

```python
def _myers(a, b):
    n = len(a)
    m = len(b)
    if n == 0:
        return [("+", line) for line in b]
    if m == 0:
        return [("-", line) for line in a]

    maxd = n + m
    off = maxd
    v = [0] * (2 * maxd + 1)
    trace = []
    a_local = a
    b_local = b
    for d in range(maxd + 1):
        trace.append(array("i", v))
        i = off - d
        k = -d
        while k <= d:
            if k == -d or (k != d and v[i - 1] < v[i + 1]):
                x = v[i + 1]
            else:
                x = v[i - 1] + 1
            y = x - k
            while x < n and y < m and a_local[x] == b_local[y]:
                x += 1
                y += 1
            v[i] = x
            if x >= n and y >= m:
                return _backtrack(trace, a_local, b_local, d)
            k += 2
            i += 2
    return []  # unreachable
```

Wait: `array("i", v)` where v is a list of ints — works.

Hmm, one concern: `array('i', v)` for v length 80001 each iteration — but with prefix/suffix stripping, maxd is small in the common case. In the 1000-different case maxd=2000, v length 4001, 2001 snapshots → 8M int32 = 32MB. OK.

_backtrack:

```python
def _backtrack(trace, a, b, d_final):
    x = len(a)
    y = len(b)
    rev = []
    for d in range(d_final, -1, -1):
        v = trace[d]
        k = x - y
        i = k + off  # need off
        ...
```

off = len(a)+len(b) — but trace arrays are indexed with off = maxd of the subproblem = n+m. So pass off or recompute as len(a)+len(b). Since a,b are the sublists, off = len(a)+len(b). Good.

```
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

Check: after the loop, x and y should be 0.

Potential index issue: v[i-1] where i-1 = k+off-1; k >= -d so i-1 >= off-d-1 >= -1... off = maxd >= d, so off-d-1 >= -1. When k = -d and d = maxd, i-1 = -1 → but the condition short-circuits on k == -d first. Good. Similarly i+1 <= off+d+1 <= 2*maxd+1 which is out of range when k=d=maxd, but short-circuit `k != d` prevents. Good.

In backtrack, v[i-1] with i = k+off; k could be -d... same short-circuit. But is |k| <= d guaranteed in backtrack? k = x-y at step d; yes invariant.

Also in backtrack, when d>0 and x==prev_x we emit "+", but need y>0. Since prev_y = prev_x - prev_k and y > prev_y after snake... Actually after the snake, either x == prev_x (then y = prev_y + 1 > prev_y >= ... ) so y >= 1. Fine.

Now verify the whole thing with an example mentally.

a = ["a","b","c"], b = ["a","x","c"].
Prefix strip: p=1 ("a"). Suffix: s=1 ("c"). Sub: a'=["b"], b'=["x"]. Myers: n=1,m=1,maxd=2,off=2,v=[0]*5.
d=0: trace[0]=[0,0,0,0,0]. k=0,i=2: k==-d → x=v[3]=0, y=0. a[0]="b" vs b[0]="x" no. v[2]=0. not done. 
d=1: trace[1]=v=[0,0,0,0,0]. k=-1,i=1: k==-d → x=v[2]=0,y=0-(-1)=1. y<m? 1<1 false. v[1]=0. x>=n? 0>=1 no. k=1,i=3: k==d → x=v[2]+1=1, y=0. x<n? 1<1 no. v[3]=1. x>=1 and y>=1? y=0 no.
d=2: trace[2]=v=[0,0,0,1,0]. k=-2,i=0: k==-d → x=v[1]=0, y=2. y<m false. v[0]=0. no. k=0,i=2: k!=-d, k!=d, v[1]=0 < v[3]=1 → x=v[3]=1, y=1. x<1 false. v[2]=1. x>=1,y>=1 → done, d=2.
Backtrack: x=1,y=1,off=2.
d=2: v=trace[2]=[0,0,0,1,0]. k=0,i=2. k==-2? no. k!=2 and v[1]=0 < v[3]=1 → prev_k=1. prev_x=v[3]=1, prev_y=0. snake: x>1? no. d>0: x==prev_x (1==1) → emit "+" b[0]="x", y=0.
d=1: v=trace[1]=[0,0,0,0,0]. k=x-y=1-0=1, i=3. k==-1? no. k!=d(1)? k==d so condition false → prev_k=0. prev_x=v[2]=0, prev_y=0. snake: x>0 and y>0? y=0 no. d>0: x==prev_x? 1==0 no → emit "-" a[0]="b", x=0.
d=0: v=trace[0] zeros. k=0, i=2. k==-d → prev_k=1. prev_x=v[3]=0, prev_y=-1. snake: x>0? no. d>0 false.
rev = [("+","x"), ("-","b")] reversed → [("-","b"),("+","x")].
Full: [("=","a"),("-","b"),("+","x"),("=","c")]. Correct.

Check the "="-and-"-" gives a: a, b, c ✓. "=" and "+" gives a, x, c ✓.

Now performance check for 1000 completely different: 2M inner iterations. Each iteration: a comparison, list index, while check. Maybe ~0.5-1.5s. Plus array snapshots 32MB allocation. Should be under 6s.

One more optimization: in the inner while for snake, `a_local[x] == b_local[y]` — fine.

Potential issue with `array("i", v)` when v contains values > 2^31 — no.

Let me also handle the case where n==0 or m==0 in _myers — done.

Also the top-level: if both empty, p=0,s=0, _myers([],[]) returns [] (n==0 branch → [] since b empty). Good.

Type hints: list[tuple[str,str]].

I think we should also avoid recursion limits — none.

One more: the `trace.append(array("i", v))` snapshot occurs at the start of each d, including d where we find the answer — needed for backtrack at that d. Yes.

Let me finalize code. Also add `from array import array` import.

I'll write it cleanly with comments.

Also consider: for very large maxd, `v = [0] * (2*maxd+1)` memory 80001 refs fine.

Final answer in a single python code block.
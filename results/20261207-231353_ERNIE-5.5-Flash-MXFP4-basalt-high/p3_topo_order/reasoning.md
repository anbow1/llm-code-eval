We need to write a topological sort with lexicographically smallest ordering, using a min-heap (Kahn's algorithm). Handle n up to 200,000 and 400,000 edges efficiently.

Let me write clean, efficient code.

```python
import heapq


def topo_order(n: int, edges: list[tuple[int, int]]) -> list[int]:
    if n < 0:
        raise ValueError("n must be non-negative")

    indegree = [0] * n
    adj: list[list[int]] = [[] for _ in range(n)]

    for a, b in edges:
        if a == b:
            raise ValueError("self-loop detected")
        if a < 0 or a >= n or b < 0 or b >= n:
            raise ValueError("edge endpoint out of range")
        adj[a].append(b)
        indegree[b] += 1

    heap = [i for i in range(n) if indegree[i] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for nxt in adj[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(result) != n:
        raise ValueError("graph contains a cycle")

    return result
```

Wait, duplicate edges. If duplicate edges appear, indegree is incremented multiple times, and adj has duplicates, so it will decrement multiple times. That works correctly — duplicates don't cause issues. Actually let me think: if we have edge (a,b) twice, then indegree[b] += 2. adj[a] has b twice. When we process a, we decrement indegree[b] twice, reaching 0 correctly. So duplicates are handled fine without deduplication.

However, deduplication could improve performance but isn't necessary. Let's keep it simple but maybe the out-of-range check is O(E) extra; fine.

Actually, should I raise for out of range? The spec doesn't mention it. Maybe better not to add unexpected errors. But self-loop is explicitly required. Let me keep self-loop detection. Out of range... hmm. Nodes are 0..n-1 per spec, so edges presumably valid. I'll leave out the range check to avoid surprises? Actually it could be nice but might raise where expected behavior is undefined. I'll keep it minimal but self-loop required.

Let me reconsider performance. Using heapq with 200k pushes is fine, ~O((V+E) log V). 400k edges building adjacency lists is fine.

One optimization: instead of heapq, we could... no, heap is needed for lexicographic smallest.

Let me make sure lexicographically smallest ordering is correct. Kahn's with min-heap always picks smallest available node → yields lexicographically smallest topological order. Yes, that's the standard greedy proof.

Edge case n=0: returns []. Good.

Let me finalize. I'll keep it clean and efficient. I'll use local variable binding for heapq functions to speed up slightly.

Let me write final.
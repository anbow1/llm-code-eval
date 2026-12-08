```python
import heapq


def topo_order(n: int, edges: list[tuple[int, int]]) -> list[int]:
    if n < 0:
        raise ValueError("n must be non-negative")

    adj: list[list[int]] = [[] for _ in range(n)]
    indegree = [0] * n

    for a, b in edges:
        if a < 0 or a >= n or b < 0 or b >= n:
            raise ValueError("edge endpoint out of range")
        adj[a].append(b)
        indegree[b] += 1

    heap = [i for i in range(n) if indegree[i] == 0]
    heapq.heapify(heap)

    result: list[int] = []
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
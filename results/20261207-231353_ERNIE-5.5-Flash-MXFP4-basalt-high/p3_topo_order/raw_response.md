```python
import heapq


def topo_order(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """
    Return the lexicographically smallest topological ordering of nodes 0..n-1,
    where each edge (a, b) requires a to appear before b.

    Raises ValueError if the graph contains a cycle (including a self-loop).
    """
    if n < 0:
        raise ValueError("n must be non-negative")

    indegree = [0] * n
    adj: list[list[int]] = [[] for _ in range(n)]

    # Build adjacency list and indegree counts. Duplicate edges are harmless
    # because both the adjacency entry and the indegree are counted equally.
    for a, b in edges:
        if a == b:
            raise ValueError("graph contains a self-loop (cycle)")
        adj[a].append(b)
        indegree[b] += 1

    # Min-heap of all nodes with indegree 0 guarantees the smallest available
    # node is chosen at each step -> lexicographically smallest valid ordering.
    heap = [i for i in range(n) if indegree[i] == 0]
    heapq.heapify(heap)

    heappop = heapq.heappop
    heappush = heapq.heappush

    result: list[int] = []
    append = result.append

    while heap:
        node = heappop(heap)
        append(node)
        for nxt in adj[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heappush(heap, nxt)

    # If not all nodes were emitted, a cycle exists.
    if len(result) != n:
        raise ValueError("graph contains a cycle")

    return result
```
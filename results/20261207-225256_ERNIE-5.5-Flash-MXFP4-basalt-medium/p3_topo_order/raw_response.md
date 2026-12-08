```python
import heapq


def topo_order(n: int, edges: list[tuple[int, int]]) -> list[int]:
    adj: list[list[int]] = [[] for _ in range(n)]
    indegree = [0] * n

    for a, b in edges:
        adj[a].append(b)
        indegree[b] += 1

    heap = [i for i in range(n) if indegree[i] == 0]
    heapq.heapify(heap)

    order: list[int] = []
    heappop = heapq.heappop
    heappush = heapq.heappush

    while heap:
        u = heappop(heap)
        order.append(u)

        for v in adj[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                heappush(heap, v)

    if len(order) != n:
        raise ValueError("graph contains a cycle")

    return order
```
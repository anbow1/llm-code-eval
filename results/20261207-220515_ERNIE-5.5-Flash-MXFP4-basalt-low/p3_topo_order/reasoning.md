We need answer single python code block complete solution. Need implement topo_order lexicographically smallest topological ordering. Constraints n 200k, edges 400k. Need efficient. Standard Kahn with min-heap O((n+m) log n). 200k log fine about second in Python maybe okay. Need handle duplicates. Self-loop cycle. Raise ValueError. Only stdlib. Need no tests/print/input. Code only.

Need be careful lexicographically smallest valid ordering among all topological sorts. Kahn min-heap yields lexicographically smallest sequence? Yes for DAG, repeatedly smallest available node. Need prove. Duplicates edges: if use indegree increment duplicates, adjacency duplicates; still works but extra. Could deduplicate? Not necessary. But self-loop indegree and adjacency. Cycle detection. n maybe 0 returns [].

Potential performance: heapq. Build adjacency list of lists. For each edge append. indegree. Push all indegree 0. Pop, append, decrement. At end if len != n raise ValueError. Self-loop: indegree[0]++, adjacency[0].append(0), never zero unless? If n=1 self loop indegree 1 no zero => cycle. Good.

But duplicates can cause indegree count and adjacency duplicate; each duplicate decremented when source processed, okay. If duplicate self loops etc.

Memory: adjacency list of 200k lists + 400k ints ~ okay. Could optimize using arrays? Standard.

Need lexicographically smallest. heapq.

Potential issue with n huge and edges list. Fine.

Need complete function. Maybe import heapq. Code block only.

Need consider type hints list[tuple[int,int]] Python 3.11.

Let's craft:

import heapq

def topo_order(n: int, edges: list[tuple[int,int]]) -> list[int]:
    adj = [[] for _ in range(n)]
    indeg = [0]*n
    for a,b in edges:
        adj[a].append(b)
        indeg[b]+=1
    heap = [i for i,d in enumerate(indeg) if d==0]
    heapq.heapify(heap)
    order=[]
    while heap:
       u=heapq.heappop(heap)
       order.append(u)
       for v in adj[u]:
           indeg[v]-=1
           if indeg[v]==0:
              heapq.heappush(heap,v)
    if len(order)!=n:
       raise ValueError("graph contains a cycle")
    return order

This is enough. But "about a second" maybe heapq with 200k okay. Could optimize by using heap of zeros and push. Good.

Need only code block.
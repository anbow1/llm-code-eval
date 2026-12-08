We need answer single python code block with complete solution. Need implement topo_order. Need lexicographically smallest topological order for n nodes, edges directed. Use Kahn min-heap. Need detect cycles including self-loop. n up to 200k, m 400k, about second. Standard heapq O((n+m)log n). Fine. Need ensure complete solution only code. No tests. Need maybe import heapq. Could optimize using adjacency list. Duplicate edges may appear. If using indegree increment per edge, duplicates cause issue? Duplicate edges: if same edge appears twice, indegree increments twice, adjacency has b twice, when processing a it decrements twice; works though unnecessary. But if self-loop, indegree self increments, cycle detected eventually? If self-loop at node not reachable from zero? Kahn will leave it. But need ValueError. Works if indegree includes self and adjacency includes itself. If duplicates? Still. Could deduplicate to reduce memory? Edges list already given. Building adjacency with duplicates can be up to 400k fine. Need perhaps handle self-loop explicitly? Not necessary but could.

Potential issue: Lexicographically smallest topological ordering among all valid. Kahn min-heap on zero indegree gives lexicographically smallest. Yes.

Need no input/print. Code block. Could include type hints. Use list[list[int]] = [[] for _ in range(n)]. For n=0 returns [].

Cycle detection: after processing, if len(result)!=n raise ValueError. This catches self loops and cycles. If n=0 no edges.

Performance: 200k nodes, 400k edges, heapq. Fine. But building adjacency with list of lists. In Python about <1s likely. Need maybe optimize with array? Standard library only. Could use heapq.

Potential memory. fine.

Need maybe deduplicate edges? Duplicate edges may appear. If duplicate, adjacency duplicates. It still works but indegree duplicates. However if there are duplicate edges and cycle? Fine. If self-loop duplicate, indegree 2, adjacency two self, never zero. Cycle. If n huge and many duplicates 400k okay.

Could deduplicate to improve? Sorting edges O(m log m) maybe slower. No need.

Need ensure no example usage. Single code block. Final only code block. 
Let's craft:

import heapq
from typing import List, Tuple? User signature uses list[tuple[int,int]]. Python 3.11. Could use built-in generics.

def topo_order(n: int, edges: list[tuple[int, int]]) -> list[int]:
    adj: list[list[int]] = [[] for _ in range(n)]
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
    if len(order)!=n: raise ValueError("graph contains a cycle")
    return order

Self-loop: if node has indegree 1, not in heap, unless other? self-loop prevents zero. If n=1 edge (0,0), order empty len !=1 raise. Good.

Potential issue duplicate edges with self-loop? no.

Need answer only code block. 
Wait system: "Reply with a single ```python code block containing complete solution. No tests, no example usage, no input(), no printing." Good.

Need maybe include from heapq import heappush, heappop, heapify for speed. Could use local variables. Fine.

Could improve performance by using heapq functions local. But okay.

Need consider n=200000, edges=400000. Building list of lists with 200k empty lists okay. Heap operations. Python about maybe 0.2s. Good.

Let's final.
We need answer only code block. Need implement topo_order n edges list. Lexicographically smallest topological ordering. Standard Kahn with min-heap O((n+m)log n). n=200k, edges 400k okay about second in Python maybe. Need handle duplicates, self loops cycle. Use heapq. Build adjacency list and indegree. For duplicates, indegree increments duplicates and adjacency duplicates; fine. Self-loop indegree and adjacency itself, cycle detected. If n=0 return []. Need type hints Python 3.11. Complete solution only code block. Ensure no tests/print/input. Could optimize memory using list of lists. 400k fine. Lexicographically smallest valid ordering: min-heap of zero indegree. Return list. Raise ValueError if len(result)!=n.

Potential issue recursion none. Good.

Need only code block.
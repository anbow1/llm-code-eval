We need answer single python code block. Need implement sliding_median efficient for n=200k k=1000 under 2 sec. Python stdlib only. Need median every window. Need design. We can use two heaps with lazy deletion? n=200k, k=1000, output ~199001. Two heaps Python with lazy deletion and lazy balance can be O(n log k) but Python maybe under 2s? 200k * log1000 ~ 2M heap ops maybe okay <2 sec perhaps. Need careful. Alternative use Fenwick tree over ranks sorted unique with counts and find kth via bit? For n=200k and k=1000, each window add/remove, query median by order statistic. Fenwick with coordinate compression. O(n log n) ~ 200k *18 ~3.6M operations, likely under 2 sec in Python? Maybe borderline but okay optimized. Two heaps with lazy deletion: ~200k*2 heap operations =400k push/pop and deletions. k fixed 1000, lazy invalid entries can accumulate? Sliding window: every element removed once. We can mark active? Need support delete arbitrary value. Standard two heaps with lazy deletion using dict counts and heaps. For each new, add; remove old lazily; rebalance top sizes counting active. Then median peek after cleaning. Number of heap operations ~ n additions + n removals? Removal doesn't push but pops invalid. Every element pushed once; each may be popped as invalid and later? We maintain maxheap lower and minheap upper. When remove old, decrement counts; don't remove from heap. Balance based on active sizes? Need clean tops and adjust. If we only clean tops, lower/upper may contain inactive deeper, causing sizes? Need active counts? Standard approach: track sizes of active in heaps? If not removing elements, to know balance, need know active counts in each heap. We can increment size_low/high on add, decrement on remove from appropriate? But removal doesn't know which heap it is in. We can maintain counts by value and heaps; sizes can be maintained based on intended partition? When remove an old value, we need know whether it belongs low or high based on current heaps, but lazy doesn't remove. Could determine from active set? We need know which side an arbitrary value is assigned. We can keep a side map? Or compute active sizes by heap membership? Alternative use two heaps with lazy deletion and `small`/`large` active counts based on value relative to current median? Messy.

Could implement "two heaps with lazy deletion and balancing by cleaning and counts of heap sizes" where when remove value, decrement a counter for both? Need know which heap contains it. Could maintain a dict value -> side? Since values can duplicate. Or use a "deleted" set counts and on removal, we know if value <= current low top? But if inactive etc. Could decide side? Hmm.

Option: Use two heaps with lazy deletion plus counts, and when adding/removing update target side based on comparator with median. For removal, decrement count of value in global map. To maintain active sizes of heaps, we could store side of each occurrence? Since each window element has a side at insertion time. Use a list side assignments per index. On removal of index i, decrement size of side[i]. But when rebalancing moves elements between heaps? In lazy deletion scheme, rebalancing by popping from one heap to other and decrement/increment side counts; but side assignment for the moved active element should change. Need update side[i]? We don't know which element moved unless maintain mapping from value occurrences? We can avoid moving individual element? Rebalance using tops only; if pop an active top from low to high, need know its index to update side? Could not need update side if we track heap active sizes? When rebalancing, we move an element from one heap to another, but the side list for its original index becomes stale. Later removal would decrement wrong side. Could keep side assignment by value counts? Another approach maintain active counts in heaps and lazily remove based on counts; when balancing, only pop and if active move; need update size_low/high directly, not side list. For removal at index, need know which heap the occurrence is in to decrement. Could determine from current value relative to heaps and counts? We could instead not maintain size side list; use lazy removal and determine balance by comparing number of active elements? Need counts.

Alternative use multiset with balanced tree? Python no stdlib balanced tree. Could use sorted list via `bisect` and insert/delete O(k) for k=1000: 200k*1000 ~200M shifts maybe too slow. But k=1000 and n=200k, C-level list insert/delete O(k) ~ 200M memmove (fast in C) maybe maybe <2s? Need median O(1). Sorted list of window size 1000; each slide remove and insert using bisect. Python `bisect.insort` on list of 1000 ~ O(1000) C memmove; 200k*1000 = 200M elements moved ~1.6GB memmove, under 2 sec maybe close. Also float comparisons and function calls. But requirement efficient. Could optimize. However code simpler. Need "well under 2 seconds" for n=200k k=1000. 200M pointer moves in C is maybe 0.1-0.3 sec? Actually list.insert uses memmove of 8 bytes per element; 200M*8=1.6GB memory writes, ~0.1s? But repeated allocations? likely <1s. Need be safe. But Python 3.11 maybe okay. Yet there is overhead of bisect per slide ~0.4M calls? n=200k only, fine. Could use sorted list and `bisect_left`/`insort`. Need handle duplicates. Complexity O(n*k) worst for k large; but k=1000. They demand efficient for that. Could be acceptable? Let's estimate: For each of 199001 windows, two O(log k) searches plus insertion/deletion O(k) in C. 200k*1000 = 200 million 8-byte moves = 1.6GB. Memory bandwidth >10GB/s, but insertion can involve shifting same list ~1000, 200k times = 200M. In Python, `list.insert` implemented in C. Time perhaps 0.2 sec? Plus deletion. Could be <2 sec. But worst-case if values ascending, bisect at end, removal first shifts all. 200k*1000 = 200M memmove, yes.

But user asks efficient n=200k k=1000. Need robust. Could implement two heaps with lazy deletion and counts. Let's design correctly. Or use Fenwick order statistics over coordinate compression; O(n log n) ~ 3.6M operations, Python maybe <1s? Need careful bit operations. Fenwick find kth O(log n). n=200k, unique 200k. 200k windows * 2 queries (even) * log n ~ 7.2M iterations, plus updates 2 per window ~7.2M? Actually n=200k: update add/remove 2 per step ~400k * log n=7.2M; queries 2 per even? For every window find kth and kth+1 if even. k=1000 even, 2 queries each ~199k*2*18=7.2M. Total ~14.4M loops, maybe ~2 sec? Could optimize median using order statistic tree? Fenwick Python loops with local vars maybe 1-2 sec. Could be okay but risk.

Alternative two heaps with "two heaps and lazy deletion + counts" can be O(n log k) and correct. Let's work out robust.

We need sliding window median. We can implement a custom "dual heap with lazy deletion and side counts" using per-index side and a lazy map. There is known technique: maintain `small` max heap and `large` min heap with lazy deletion. Track `small_size` and `large_size` active counts. On add new element: push into one heap based on comparison, increment size. On remove old: decrement count in `deleted` dictionary. But how update small_size/large_size? Need know which heap old belongs to. We can maintain an array `belongs[i]` updated when an element is assigned/moved. But rebalancing moves top element from one heap to other; need know which index of moved element to update belongs. If heap stores tuples (value, index), when moving, we know index. Great! We can push with index. Duplicates fine. On removal of index i, we know belongs[i] at removal time, decrement corresponding active size and increment deleted[value]? But if an element was moved, belongs updated when popped from heap during rebalance. Good. Need also handle lazy deletion: when cleaning top, pop if its index no longer in window or belongs side? Need track active boolean `active[index]`. For each element, active while in window. On removal, set active[i]=False, decrement size_side, increment del_count? Actually to lazily remove from heap, we can check active[i] when popping. No need del count by value because heap entries include index. But duplicate values with different index fine. So heaps store (value, index). When remove index, set active False and decrement side size. If heap top inactive, pop until active. Rebalance based on active sizes. Great! This is simple. Need ensure each active element resides in heap corresponding to `belongs[i]` and that belongs matches heap it's actually in. On add: decide side, push, belongs[i]=side, size_side++. On rebalance: if small_size > large_size+1, pop active from small (max heap using negative value), push into large, belongs[idx]=large, size_small--, size_large++. Similarly. But if top inactive, pop. For even k, sizes equal. For odd, small one extra. When remove: active[i]=False; decrement size of belongs[i]. But if belongs[i] maybe side? Yes. The element remains in heap inactive; later popped during top clean/rebalance. Good. Need if removed element was already popped from heap during a previous rebalance? Wait active element can be popped and moved, belongs updated. If it is inactive (removed), it might be popped later. It remains in heap until top. We don't pop arbitrary. If a removed element is not at top, stays. When it becomes top, pop. Good. But potential issue: rebalancing pops only from top after cleaning; if active sizes require moving but top active. Fine. We need clean both heap tops before median and rebalance.

Add/remove sequence: sliding window. For first window add 0..k-1. Then for i from k to n-1: remove i-k, add i, rebalance, median. We can call add then remove or remove then add. Need maintain sizes. For k=1 special? Works. For even k: small size = k//2, large size = k - k//2. For odd: small = (k+1)//2, large = k//2. Median = -small[0] for odd; for even mean of -small[0] and large[0] /2. Need ensure large has at least one for even k. k>=1. For k=1, even? k=1 odd median small top. For even k, large size = k/2. If small size = large size = k/2. large nonempty. Fine.

But there's a subtlety: When add new element, we push into small or large based on comparison with current small top maybe. If small empty. Then rebalance. On removal before add? If we remove then add, current median may be from window size k-1. But side sizes active k-1; balance may not hold for k-1? We don't need. But adding uses compare with small top, which may be valid. Could do add then remove to keep k? But then active size k+1 and rebalance after. If remove first, active k-1, then add k. Need rebalance after add. But add side decision uses small top possibly valid. Either. We need when removing an element from a heap, don't physically remove; sizes decrement. If we then add and rebalance. But if removed element was top inactive, clean during add? We can clean. Let's implement robust functions.

Potential problem: active sizes tracked via belongs[i]. On add, choose side:
- If small empty or x <= -small[0] (current max of lower) push small. Else large.
But if small top inactive? We should clean heaps before comparing. But heaps may have inactive top from prior removal. We can clean small and large before add? Could. However if small top inactive, size_small active may be >0 but top invalid. Need pop. We can clean heaps at beginning of add. But if after remove sizes maybe small empty? Let's design add(i,x):
```
if not small or x <= -small[0][0]? 
```
Need clean small first if inactive. But `small` could be empty while size_small=0. If size_small=0 and large has elements, choose large? Actually if small empty, x should go small? But balance? Let's use compare with median? Simpler: push to small if small empty or x <= -small[0][0], else large. But if small has only inactive entries, cleaning necessary. We can clean at start of add. But cleaning uses active flag. Since we call add for new index after setting active[i]=True? We can set active before push. Remove old before? Let's decide sequence.

Could do for each new i:
1. If i>=k: remove i-k.
2. add i (active true, push)
3. rebalance.
4. record.
When remove, set active false, decrement side size. It may be that small top inactive. Add cleans. Rebalance cleans. Good.

Need clean function:
```
def clean_small():
    while small and not active[small[0][1]]:
        heappop(small)
def clean_large():
    while large and not active[large[0][1]]:
        heappop(large)
```
But `active` is bool list. For a moved active element, active true and belongs side updated. Fine. For inactive top pop. But what if top active but belongs side stale? Shouldn't.

Rebalance:
```
clean_small(); clean_large()
while small_size > large_size + 1:
    # move max small to large
    val, idx = heappop(small)  # max is -val
    # It should be active after clean
    heappush(large, (-val, idx))  # large minheap stores actual value
    belongs[idx] = 1
    small_size -= 1; large_size += 1
    clean_small()
while large_size > small_size:
    val, idx = heappop(large)
    heappush(small, (-val, idx))
    belongs[idx] = 0
    large_size -=1; small_size +=1
    clean_large()
```
Need if after moving from small, top of large maybe inactive? Large min top could be inactive; but median later cleans. Balance sizes correct. Could continue loops. For first while if small_size > large_size+1, move. For second if large_size > small_size. What about if small_size < large_size? yes. If k even, target sizes equal; if small_size = large_size+2? loop. If large > small by 1? For even k, target equal, but after add maybe large > small? second moves if large > small. If odd, target small=large+1. If large > small, move. If small > large+1 move. Good.

Need initial fill: active=[False]*n? Could allocate n bool. For i in range(k): add. Then rebalance. But add uses clean and compares. Need active for old? Not yet. For i<k, active[i]=True before add. Then after all, rebalance. For k maybe 1.

Potential issue in add comparison: If small empty or x <= -small[0][0], push small. But small top may be inactive. We clean before. But if small_size=0 but heap not empty inactive, clean empties. If small empty and large nonempty, push small? For balance maybe okay. But what if x should go large to maintain median? Rebalance fixes. For standard median, adding to small if x <= current max lower. If small empty, push small. Fine.

But need store value as float? nums list[float]. We can use values as given. Return float. For even mean `(a+b)/2` where a,b floats. Python `/` float. For odd, return float(-small[0][0]) maybe if value int? Type hints float but values may int; cast float. Use `float(...)`. For even, `(-small[0][0] + large[0][0]) / 2.0`. Need ensure large[0] active after clean. Clean before median.

Potential performance: Heaps store tuples (value, index). n=200k, each push/pop. In worst-case with lazy deletion, each element can be pushed at most? A rebalance may move it between heaps? Standard rebalancing each add may move at most? Could an element be moved multiple times? In median maintenance, each new element may cause at most constant moves? Actually rebalancing while loops can move multiple? In two heaps with size difference at most 1 after add/remove, could move O(1) per step? Let's analyze. After remove one and add one, sizes before rebalance can differ. At most? We remove from one side and add to one side. Active sizes sum k. Could differ by up to 3? Since before step balanced. Remove side A: diff maybe -1. Add side B: diff maybe +/-2. While loops move at most 1 or 2? Each iteration moves one and changes diff by 2. At most constant. But lazy deletion can cause heap top inactive and popping many. Each inactive element popped once, so total O(n). Each element may be moved between heaps due to rebalancing? In two heap algorithm, elements can move multiple times? Let's see. Each new element can cause one or two moves. A particular old element might move? Rebalance moves top of one heap, which could be old. Could an element move back and forth? Standard two heaps with size constraint and median can have old elements move rarely? For arbitrary sequence, a low value in small may move to large only if small too big; could later move back? Suppose small too big due to adding high? Hmm. But each rebalance moves at most constant per step, total O(n). Even if same element moved multiple times, O(n) moves. Good.

But potential issue with lazy deletion and active size counts: We decrement size when removed, but the element may still be in heap. When rebalancing, if we need move from small and small_size>large+1, we clean top. The top after cleaning is active. Move. Good. If small_size>... but after cleaning small heap empty? That would mean size_small positive but no active in small. Could that happen? We maintain size_small as active count for elements believed in small. If all small elements inactive, size_small would have been decremented on removal to 0. So if >0, at least one active in small, but could be not top? Clean will eventually find active? Wait heap may contain active elements deeper, top inactive. Clean pops inactive until active. There is at least one active, so top eventually active. Good.

Need active array length n. For each i in range(n): if i<k add; else remove old then add. But if we remove before add, active old false. `belongs` for old. Size decremented. Add new active true. Then rebalance. For initial fill, add all then rebalance. Could just loop i 0..n-1 with removal if i>=k, add, rebalance, record if i>=k-1. This works. For i<k, no removal, add. After add for each i<k, should we rebalance each time? If we record only at i>=k-1, but need maintain balanced sizes for add comparisons. We can rebalance after each add, or only after full window. If we don't rebalance during initial fill, small/large sizes may become unbalanced, but add comparison with small top maybe still okay? Need for first window median. Could add first k without rebalance then rebalance once. But add chooses side based on small top; without rebalance, small may grow too much? Actually if no rebalance, small could contain all if values descending? Add logic: if small empty or x <= max small, push small; else large. For ascending values, first small, subsequent larger -> large; sizes roughly half. For descending, all go small, small_size k, large 0. Then rebalance once moves half. That's fine. But during add for i<k, active all. No removal. We can just add all first k then rebalance. But simpler loop rebalance each i; O(n) extra constant. Fine.

Need clean heaps before median and before add. Let's write with local variables for speed? n=200k small. Could optimize.

Let's test mentally.

```
import heapq
def sliding_median(nums,k):
    n=len(nums)
    if k<1 or k>n: raise ValueError
    small=[] # max via -value, entries (-val, idx)
    large=[] # min (val, idx)
    active=[False]*n
    belongs=[0]*n # 0 small, 1 large
    small_size=0; large_size=0
    res=[]
    # functions? nested calls overhead. Could inline loops.
    for i in range(n):
        if i >= k:
            old=i-k
            active[old]=False
            if belongs[old]==0: small_size-=1
            else: large_size-=1
        # add nums[i]
        active[i]=True
        x=nums[i]
        # clean small top? For comparison need current max lower. If small empty or top inactive. But we can clean small only maybe.
        # We need decide side. Clean small if top inactive.
        while small and not active[small[0][1]]:
            heapq.heappop(small)
        if not small or x <= -small[0][0]:
            heapq.heappush(small, (-x, i))
            belongs[i]=0
            small_size +=1
        else:
            heapq.heappush(large, (x, i))
            belongs[i]=1
            large_size +=1
        # rebalance
        while small and not active[small[0][1]]:
            heapq.heappop(small)
        while large and not active[large[0][1]]:
            heapq.heappop(large)
        while small_size > large_size + 1:
            # pop active small
            neg, idx = heapq.heappop(small)
            # after clean top active
            heapq.heappush(large, (-neg, idx))
            belongs[idx]=1
            small_size -=1; large_size +=1
            # clean small top maybe next loop
            while small and not active[small[0][1]]:
                heapq.heappop(small)
        while large_size > small_size:
            val, idx = heapq.heappop(large)
            heapq.heappush(small, (-val, idx))
            belongs[idx]=0
            large_size -=1; small_size +=1
            while large and not active[large[0][1]]:
                heapq.heappop(large)
        # Maybe need clean small after large loop? next median.
        while small and not active[small[0][1]]:
            heapq.heappop(small)
        while large and not active[large[0][1]]:
            heapq.heappop(large)
        if i >= k-1:
            if k & 1:
                res.append(float(-small[0][0]))
            else:
                res.append((-small[0][0] + large[0][0]) / 2.0)
    return res
```
Need check rebalancing loops: In first while, after moving, clean small. But what if large top inactive? Not relevant for sizes, but later second loop maybe. In second while, after moving from large, clean large. But if small_size still > large_size+1? Could both conditions hold? After second loop? Let's reason. We do first while to ensure small not too big, then second to ensure large not too big. Could second make small too small and small_size > large_size+1? Moving from large to small decreases large and increases small. If large_size > small_size, after moving one, large-- small++. Suppose before second: small=0, large=2 (k=2 even). Move: small=1, large=1. Not first condition. Suppose small=0 large=3 k=3 odd target small=2 large=1. Move: small=1 large=2. Now large_size > small_size (2>1), second loop continues? while large_size > small_size: yes move again -> small=2 large=1. stop. Fine. Could after first while, large_size > small_size? First while moves from small to large, which increases large, decreases small. It might create large > small, then second fixes. Could second fix create small too big? Example k even target equal. Suppose before: small=0 large=4 (sum4). First no. Second: 4>0 move ->1,3; 3>1 move ->2,2 stop. Not first. If before small=1 large=4 sum5 odd target small3 large2. First? small > large+1? 1>5 no. Second: 4>1 move ->2,3; 3>2 move ->3,2 stop. Good. Could first loop run multiple and second. Sum k. Conditions are disjoint? First ensures small <= large+1. Second ensures large <= small. Combined small >= large and small <= large+1 => small=large or small=large+1. Good. If first loop moves, then second maybe. If second moves, could small become > large+1? It stops when large<=small. If large becomes <= small, then small >= large. Could small be > large+1? If after a move from large to small, large decreases, small increases, difference small-large increases by 2. It stops when large <= small, i.e., difference >=0. Could difference be >1? Suppose before second large=3 small=0 diff large-small=3. Move1: large2 small1 diff1. Condition large>small (2>1) move2: large1 small2 diff -1 stop. small-large=1. Not >1. Suppose before large=4 small=0: move ->3,1 diff2; move ->2,2 stop. diff0. In general each move changes diff by 2, starting positive odd/even. Stops at diff <=0; last diff is 0 or -1, so small-large <=1. Thus first not violated. Good.

But there's subtle bug: We clean only small before add. If small top inactive but small heap may have active; cleaning removes inactive. If small becomes empty but small_size >0 impossible as argued? Wait small_size counts active in small. If small top inactive and we pop all inactive, if there are active deeper, heap not empty. If no active, small_size should be 0. But what if small_size >0 and small heap empty due to an active element moved? Moves update sizes. So no. Good.

But add comparison uses cleaned small. However if small_size=0 but large has active, small empty, push x to small. Rebalance may move from large if large_size > small_size (1? after push small=1 large maybe >1). For initial ascending: i0 small=1 large0. i1 x>small top -> large1. sizes 1,1. i2 x>small top? small top is min? Wait small max is first value. x> first -> large, large_size2 small1. Rebalance large>small: move min large (second value) to small. small top becomes second, large has third. Good. This maintains lower half. Works.

Potential issue with values and heap tuple ordering: For small max-heap, entries (-value,index). If values equal, index tie. Fine. For large min-heap entries (value,index). If values equal, index. Active check by index.

Need cast to float. For even if values are ints, expression yields float due /2.0. For odd, `float(-small[0][0])`. Good.

Need raise ValueError if k<1 or k>len(nums). If nums empty and k? k >0 > len 0, raises. If k<1 raises. If k=0 and nums empty? condition k<1 true. Good. Need maybe k not int? Type hints. Not required.

Performance: The code has repeated heapq module attribute lookups. Could import heapq and alias heappush/heappop. Use local variables. We can optimize. n=200k, okay. But need ensure under 2 sec. Let's benchmark mentally. 200k iterations, each with while loops. Heap operations ~ push n + pop n + moves. Maybe ~1M heap operations, each O(log 1000) ~10 comparisons in C. 10M operations. Python loops ~ maybe 0.5s. Fine.

However, consider lazy deletion with `active` bool list. In worst-case, inactive entries accumulate until top. Could heap sizes grow large? Each element pushed once, and popped either when moved or cleaned. Total O(n). Good.

Let's test small cases manually.

nums [1,2,3], k=2. n=3.
i=0 add1 small [(-1,0)] sizes1,0. rebalance none. i<1 no.
i=1 remove none. add2: clean small top active. x=2 <= -(-1)=1? no -> large (2,1). sizes1,1. rebalance. record i>=1: even k: (-small top=1 + large top=2)/2=1.5. correct [1,2].
i=2 remove old0: active0 false, belongs0=0 small_size0. add3: clean small? small has (-1,0) inactive, pop, empty. x=3, small empty -> push small (-3,2), small_size1. large currently [(2,1)] size1. rebalance none. record: small top3, large top2 -> median (3+2)/2=2.5. But wait after removal, large should contain 2, small 3; lower half should be 2, upper 3, median 2.5. Our small contains 3, large contains 2, but median formula small top and large top gives (3+2)/2 same. However for even median, small top should be lower of two middle? If small contains 3 (larger) and large contains 2 (smaller), average same. But does this violate ordering? Rebalance sizes equal but no guarantee all small <= large. Our add logic and rebalance should maintain? Here after removing 1, active {2,3}. small had 1 inactive, large 2. Add 3: cleaned small empty, pushed 3 to small. Now small=3, large=2, violates small max <= large min. Rebalance only balances sizes, not ordering! Ah! Critical. In two heaps, when adding after removal, choosing side based on cleaned small when small empty can put new value in small even though large has smaller. Standard lazy deletion two heaps must handle deletion side and maintain ordering; rebalancing only sizes doesn't fix cross-order if an element is inserted into wrong side due to stale heap? Wait in standard algorithm, if small is empty after removing max, and large has 2, adding 3 should go large because x > current median? But small empty, no lower. However active set has large 2; median of {2,3} should lower=2 upper=3. If push 3 to small, then small max=3 > large min=2. Rebalance sizes equal no swap. For median even average same, but for future additions/comparisons and odd medians, wrong. Need maintain heap property: all small <= all large. Rebalancing only sizes insufficient if insertion side based on stale empty small.

Need fix. Standard two heaps with lazy deletion and active sizes needs choose side based on current median or ensure ordering. If small empty but large nonempty, should push to large? Actually if small empty, all active elements are in large. New x could be less than large min; then should go small, and maybe move? We can decide based on large min if small empty? General: To maintain partition, insert into small if x <= current max lower. If small empty, lower empty; but there are active in large. The median boundary is large min. If x <= large min, it should go small (lower), else large. If small empty and large nonempty, compare x <= large[0]. If yes push small; else push large. But if push small and x > large min? Not. Need clean large. Alternatively after insertion, rebalance and also swap tops if small max > large min. We can add a cross-order correction in rebalance: after size balancing, if small and large and -small[0][0] > large[0][0], swap tops. This would fix. Need update belongs and sizes (sizes unchanged) when swapping. That may be simplest. But need ensure active tops. Add a loop while small and large and small top > large top: pop both active, push swapped, update belongs. But each swap fixes order. Could happen at most? Need efficient. Or choose side correctly using large min when small empty. But cross-order can also arise from removals? Example above. A swap after add would fix. Standard two heaps with lazy deletion often include rebalancing by sizes and order. Let's incorporate a final `while` to ensure max(small) <= min(large). But can there be many inversions? Each step at most? Let's analyze. With lazy deletion, inactive tops cleaned. Active sets partitioned by belongs may be cross. Insertion can create at most one inversion? Removal doesn't change values in heaps, just active; can make a previously inactive top active? No active only removed. It can expose active values; but those values were already in heaps and partition maybe? If an element was inactive on top and removed? Actually active true only for window. When old removed, set false. It cannot become active. So active set shrinks by removal and grows by add. Partition can become invalid due to removal exposing? Suppose small contains values all <= large before removal. Remove an element from small that was max, then small max decreases, still <=. Remove from large min, large min increases, still >=. So removal preserves order among remaining active if partition was valid. Adding a new element can create at most one out-of-order element relative to boundary. If inserted into small but x > large min, then small max may be x (if x largest) > large min. Swapping x with large min fixes. If inserted into large but x < small max, swap. Could there be multiple inversions? Only new element can be out of place; existing partition valid. If inserted into small and x > large min, then x is greater than all large? Actually large min is smallest in large; x > large min, but x may be less than some large. To restore, x should be in large, and the current large min should be in small. Swap x with large min. After swap, small max becomes old large min (which is <= all large and <= x? Need old large min <= x yes; but is old large min >= all small? Since before insertion small max <= old large min, yes). Large min becomes x; need x <= all other large? x might be > some large? Wait if x inserted into small and x > large min, x could be greater than some other large elements. But large min is the smallest large. If x > large min, swapping x with large min puts x into large. Is x <= all other large? Not necessarily: other large could be smaller than x but larger than min. Example small existing [1], large [5,6], insert x=7 into small because small empty? Actually small not empty. If x=7 > small max 1, our add would put large, not small. To insert into small, condition x <= small max. If small max <= large min before. If x <= small max <= large min, then x cannot be > large min. Wait! If partition valid and small nonempty, add logic ensures x <= small max <= large min if goes small, so no inversion. If small empty, no small max. Then insertion into small can be > large min. But only one element in small (x), large may have multiple. Swap x with large min. After swap small has old large min, large has x plus rest. Need x <= all other large? Not necessarily, but partition condition requires max small (old large min) <= min large. New large min = min(x, old second large). If x > old second large, then min large = old second large, which is >= old large min = small max? Since old large sorted, old second >= old min. So condition holds: small max old min <= old second. x can be anywhere in large; fine. So one swap suffices. If small empty and x <= large min, push small, valid (small max x <= large min). If x > large min, push small then swap with large min. Alternatively push large if x > large min. But after removal, small could be empty and large nonempty; choose based on large min. Simpler: in add, if small empty:
- clean large; if large and x > large[0][0], push large; else push small. But if small empty and large empty, push small.
This avoids inversion. But what if small nonempty but its top inactive? clean. Partition valid before add. If x <= small max, push small valid; else push large valid. So no cross inversion. The previous issue arose because small empty after cleaning but we didn't consider large. We can fix add logic:
```
clean_small()
if not small:
    clean_large()
    if large and x > large[0][0]:
        push large
    else:
        push small
else:
    if x <= -small[0][0]: push small
    else: push large
```
But what if small_size>0 but small heap empty? impossible. What if small empty but small_size>0? impossible. Good.
Alternatively add cross-order correction. Which is more robust? Cross-order correction after rebalance can handle any. But need maintain sizes and belongs. Let's consider using simpler add logic plus maybe final correction for safety. The add logic with small empty checking large ensures insertion side valid relative to current partition. Need also if small nonempty but large empty? Partition valid, x > small max -> push large, valid; x <= -> small. Fine. If small empty and large nonempty, if x <= large min push small else large. If x == large min, push small (<=). Then small max = large min, valid. If large has duplicates, fine.

What if small empty but large has inactive top; clean large. If large becomes empty, push small. Good.

Need also when small empty but small_size? no.

Let's re-evaluate example: after remove 1, small_size0, small heap has inactive -1. add3: clean small pops inactive, small empty. clean large top 2 active. x=3 >2 -> push large. sizes small0 large2. Rebalance: large_size>small_size: pop large min 2 -> small, large 3. sizes1,1. median (2+3)/2=2.5. Correct. For next, etc.

Need ensure rebalancing preserves order when moving from large to small: move min large to small. Since large min >= all small? Before move if partition valid, yes. After moving min to small, small max becomes that min, which is >= previous small max and <= remaining large min. Valid. Moving max small to large: small max <= large min; moving it to large, new large min maybe that max <= old large min, and small max decreases. Valid. So partition maintained.

Thus add logic with small empty check large is enough. Need clean large before compare when small empty. But if small nonempty, do we need clean large? Not for add. But large top may be inactive; doesn't affect insertion side? Partition among active still valid; large min active might be deeper. If x > small max, push large; if there is inactive smaller in large, doesn't matter. But for future median clean. If x <= small max push small. Valid. If small max active. Good.

What if small heap has inactive top but small_size>0; we clean small. If after cleaning small empty but small_size should be 0. Good.

Need also when k=1: small initially? i0 add: small empty, large empty -> push small. sizes1,0. record odd small top. i1 remove old: small_size0. add new: clean small pops old inactive -> empty. clean large empty. push small. record. Works. Heap small may accumulate inactive? It pops each old when new add because small empty? Actually after remove old, small_size0, small heap has old inactive. Add new: clean small pops old. Then push new. So heap size1. Good.

For k=2 example, after i2, small has 2, large3. i3 maybe remove1? Already. Let's test [1,2,3,4], k=2.
i0 small1.
i1 add2 large. sizes1,1 median1.5.
i2 remove1 small_size0; add3: clean small pops1; small empty; large top2; 3>2 -> large. sizes0,2. rebalance large>small: pop2 to small; sizes1,1. small2 large3 median2.5.
i3 remove2: belongs small -> small_size0. add4: clean small pops2; small empty; large top3; 4>3 -> large. sizes0,2. rebalance pop3 to small; small3 large4 median3.5. Correct windows [2,3] 2.5, [3,4]3.5.

Now consider duplicates and add with small empty. Fine.

Need maybe use `active` list of bool. For removed old, if belongs side. But what if old was already inactive? We only remove each index once when it leaves window, so active true. Good.

Potential issue: When moving an element during rebalance, we update belongs. But what if that element was removed? We only pop active after cleaning. In rebalance, before heappop small in first loop, we cleaned small at top of loop? We need ensure top active. In code, after add, we clean small and large before rebalance. Then first while condition based sizes. At start of each iteration, top should be active? We clean after each move. But if condition true and small top inactive? We clean before loop and after each move. So yes. In second loop, we clean large before and after each move. But after first loop, large top might be inactive? First loop moves from small to large; large may have inactive top. Second loop condition large_size>small_size. If true, we need pop active from large. We must clean large before pop. In code, after first loop, we can clean large before second. In my earlier code, I cleaned large before rebalance, but first loop may push to large and not clean large. If second loop executes, top could be inactive. Need clean inside second loop before heappop. Similarly first loop after second? We don't loop back. But final median cleans. For correctness of second loop, clean large at start of each iteration. Let's structure robustly.

Pseudo:
```
# after add
while small and not active[small[0][1]]: heappop(small)
while large and not active[large[0][1]]: heappop(large)

while small_size > large_size + 1:
    # clean small (should be active)
    while small and not active[small[0][1]]: heappop(small)
    neg, idx = heappop(small)
    heappush(large, (-neg, idx))
    belongs[idx]=1
    small_size -=1; large_size +=1
    # optionally clean large? not needed for first condition, but if next first iteration small top maybe inactive; clean at top.
while large_size > small_size:
    while large and not active[large[0][1]]: heappop(large)
    val, idx = heappop(large)
    heappush(small, (-val, idx))
    belongs[idx]=0
    large_size -=1; small_size +=1
    # clean small? not needed for second condition, but if next second iteration large top maybe inactive; clean at top.
```
But what if after second loop, small_size > large_size+1? We argued no. But what if first loop didn't run enough due to large top inactive? Sizes independent. Fine.

However, there is a subtle issue: In first while, after moving from small to large, large may now have an inactive top. But first condition only depends on sizes; if still small_size > large_size+1, next iteration pops from small. We clean small at top. Fine. After first loop, second loop cleans large. Good.

Need clean small before add. But if small_size=0 and small heap has inactive, clean. If small empty and large nonempty, clean large. We need maybe clean large before checking. Code:
```
while small and not active[small[0][1]]:
    heappop(small)
if not small:
    while large and not active[large[0][1]]:
        heappop(large)
    if large and x > large[0][0]:
        heappush(large,(x,i)); belongs[i]=1; large_size+=1
    else:
        heappush(small,(-x,i)); belongs[i]=0; small_size+=1
else:
    if x <= -small[0][0]:
        heappush(small,(-x,i)); belongs[i]=0; small_size+=1
    else:
        heappush(large,(x,i)); belongs[i]=1; large_size+=1
```
But what if small heap not empty but all inactive? We clean until empty. If small_size>0, there must be active, so not empty. Good. If small empty and large has inactive top, clean. If large empty after cleaning but large_size>0 impossible. Good.

Need active set before add. For i>=k, remove old before add. We set active[old]=False. For i<k, no removal. For new i, set active[i]=True before add. Good.

Potential issue: If we remove old and it was in small, small_size--. If small heap top is old inactive. Add cleans. If old not top, remains. Fine.

Now, is add logic enough to maintain partition if small empty and large nonempty? Yes. What if small nonempty but small top active, but there are active elements in large smaller than small max due to previous bug? We assume invariant. Initially true. Operations preserve as argued. Need prove removal preserves: removing an element from small can only remove a value; max small may decrease or stay. Partition max small <= min large remains. Removing from large can only increase min large or stay. If remove all large, min undefined. If remove all small, small empty. Add handles. Rebalance moves preserve. Good.

Now performance. We can optimize by using local aliases:
```
from heapq import heappush, heappop
```
Inside function assign `push=heappush`, `pop=heappop`? Module functions. Could just use heapq.heappush. 200k fine. But to be safe, alias at module? The answer code block can import heapq. Inside function:
```
push = heapq.heappush
pop = heapq.heappop
```
Then use. But nested loops with local variables.

Need return list[float]. Could preallocate? Not necessary. But for performance, maybe `res = []` append. 199k floats. Fine.

Let's consider alternative simpler sorted list. Which is safer? Two heaps code more complex but O(n log k) and likely fast. Need ensure no hidden bug. We can also include final cross-order correction to be extra safe, but may add overhead. Could implement add logic and no correction. Let's test more random mentally.

Test nums [5,4,3,2,1], k=3.
i0 add5 small [5] sizes1,0.
i1 add4: small top5, 4<=5 -> small. sizes2,0. rebalance small>large+1? 2>1 yes move max small=5 to large. small [4], large[5]. sizes1,1.
i2 add3: small top4, 3<=4 -> small. sizes2,1. rebalance none (2>2? no). window [5,4,3] sorted 3,4,5 median4. small max4, large5. good.
i3 remove0 (5): belongs large -> large_size0. active5 false. add2: clean small top4 active. x=2<=4 -> small. sizes3,0? Wait small_size was2? Let's track after i2: small_size2 (4,3), large_size1 (5). Remove 5 from large -> large_size0. small_size2. Add2 to small -> small_size3. Rebalance: small_size3 > large0+1=1. Move max small. Clean small top4 active. pop4 -> large, small_size2 large1. Now small_size2 > large1+1=2? false. large_size1 > small_size2? false. Active window [4,3,2] sorted2,3,4 median3. Our small contains? After move: small had [4,3,2], pop4 -> small [3,2] max3, large[4]. median small top3. Correct. Note 5 inactive in large? Wait large had 5 inactive, then push4. large heap contains (5,0) inactive and (4,idx3). top is 4 active (since 4<5). Good. small_size2 large_size1. Median odd small top3. Good.
i4 remove1 (4): belongs? 4 moved to large at i3, belongs[3]=1. large_size-- from1 to0. active4 false. add1: clean small top3 active. x=1<=3 -> small. small_size3, large0. Rebalance: small3>1 move max small3 to large. small_size2 large1. Active window [3,2,1] sorted1,2,3 median2. small after pop3: [2,1] max2, large[3] (plus inactive4,5 maybe top3 active). median2. Correct. Good.

Test duplicates [1,1,1,1], k=2.
i0 small1 size1.
i1 add1: small top1, x<=1 -> small size2. rebalance small>large+1: 2>1 move max small. Heap small entries (-1,0),(-1,1). pop max? Tuple (-1,0) vs (-1,1): smaller tuple (-1,0) is max value tie index0. Pop idx0 to large. small idx1, large idx0. sizes1,1. median (1+1)/2=1.
i2 remove0: belongs large -> large_size0. active0 false. add1: clean small top idx1 active. x<=1 -> small size2. rebalance small>1: pop max small. small has (-1,1),(-1,2). pop idx1 to large. large has idx0 inactive, idx1 active. top? large min tuple (1,0) inactive, then (1,1). Rebalance sizes1,1. median: clean small top idx2 active; clean large pops idx0 inactive, top idx1. average1. Good.
i3 remove1: belongs large (idx1 moved) -> large_size0. active1 false. add1: clean small top idx2 active. x<=1 -> small size2. rebalance pop max small. small has idx2,idx3. pop idx2 to large. large has idx0 inactive, idx1 inactive, idx2 active. sizes1,1. median clean large pops inactive to idx2. average1. Good. Works.

Potential issue: In add when small empty and large nonempty, we compare x > large[0][0]. If large top inactive, we clean. Good. If large has duplicates and x equal, push small. Partition max small = x = large min, valid. Later rebalance may move. Fine.

Now, could `small_size` and `large_size` become inconsistent with active elements due to moving an element that is inactive? We ensure pop active. In first while, after clean small top active. In second, clean large. Good. When adding, we push active. When removing, decrement side. When moving, update belongs and sizes. Good.

Let's consider when remove old and belongs side but old might have been moved multiple times; belongs current side. Good.

Now, code style. Need only code block. No tests. The final answer should be a single ```python code block. We can include imports. Need no printing/input.

Let's write optimized code:

```
import heapq
from typing import List

def sliding_median(nums: list[float], k: int) -> list[float]:
    n = len(nums)
    if k < 1 or k > n:
        raise ValueError("k must be between 1 and len(nums)")
    small = []  # max-heap of (-value, index)
    large = []  # min-heap of (value, index)
    active = [False] * n
    side = [0] * n  # 0 small, 1 large
    small_size = 0
    large_size = 0
    out = []
    push = heapq.heappush
    pop = heapq.heappop

    for i in range(n):
        if i >= k:
            old = i - k
            active[old] = False
            if side[old] == 0:
                small_size -= 1
            else:
                large_size -= 1

        active[i] = True
        x = nums[i]

        # Clean the top of small before deciding where to insert.
        while small and not active[small[0][1]]:
            pop(small)

        if not small:
            # If small is empty, use the smallest active value in large
            # as the boundary.
            while large and not active[large[0][1]]:
                pop(large)
            if large and x > large[0][0]:
                push(large, (x, i))
                side[i] = 1
                large_size += 1
            else:
                push(small, (-x, i))
                side[i] = 0
                small_size += 1
        else:
            if x <= -small[0][0]:
                push(small, (-x, i))
                side[i] = 0
                small_size += 1
            else:
                push(large, (x, i))
                side[i] = 1
                large_size += 1

        # Rebalance sizes, discarding inactive entries as they surface.
        while small_size > large_size + 1:
            while small and not active[small[0][1]]:
                pop(small)
            neg, idx = pop(small)
            push(large, (-neg, idx))
            side[idx] = 1
            small_size -= 1
            large_size += 1

        while large_size > small_size:
            while large and not active[large[0][1]]:
                pop(large)
            val, idx = pop(large)
            push(small, (-val, idx))
            side[idx] = 0
            large_size -= 1
            small_size += 1

        if i >= k - 1:
            while small and not active[small[0][1]]:
                pop(small)
            while large and not active[large[0][1]]:
                pop(large)
            if k & 1:
                out.append(float(-small[0][0]))
            else:
                out.append((-small[0][0] + large[0][0]) / 2.0)

    return out
```

Need check if after rebalancing second while, small top may be inactive? For median we clean both. Good.

Potential bug: In rebalance first while, after moving from small to large, if large top inactive, second while cleans. If first while condition still true, next iteration cleans small. But what if small becomes empty while small_size > large_size+1? That would imply small_size positive but no active in small, impossible. But due to bug? Suppose small_size=2, large_size=0, small heap contains two active? yes. Pop one, small_size1. Condition 1>1 false. If small_size=3 large0, pop one ->2>1 true; pop another ->1>1 false. Need two active. Fine.

Potential bug: In add when small empty, we clean large. But what if large_size >0 and large heap top active? okay. If large has inactive top and active deeper, clean. If large becomes empty but large_size>0 impossible. Good.

Potential issue with `active` list bool and `side` list int. n=200k fine.

Let's consider if k=n. Loop i from 0 to n-1. For i<k no removal. Add all, rebalance each step. At i=n-1 record. No removal. Works. For k=1, i>=1 removal old, add. Works.

Need maybe if nums contains NaN? Comparisons with NaN weird. Not specified. Ignore.

Could there be a more efficient approach using `sortedcontainers` not allowed. Our solution good.

Let's further analyze correctness of add logic when small empty but large nonempty and x > large min. We push large. Then rebalance may move min large to small if large_size > small_size. Suppose k even? Let's test a case where small empty, large has many, add x very large. Push large, large_size = old+1, small0. Rebalance second while moves min large to small repeatedly until sizes balanced. This will move old large min(s) to small, not x unless x is min. If x very large, it stays large. Partition valid. If x small, push small. Then small_size1, large old. Rebalance first/second? If k maybe even, large_size > small_size, move min large to small. Could move a value larger than x? Wait if x <= large min, small max x <= large min. If large_size > small_size, move min large (which >= x) to small. Then small has x and y>=x, max y. large remaining min >= y. Partition valid. Good.

What if small nonempty but large empty and x > small max -> push large. large_size1 small maybe. Rebalance if large_size > small_size? For k? Suppose small_size large? If large_size > small_size, move min large (x) back to small. That could happen if small_size=0? But small nonempty so small_size>=1. large_size1 > small_size? only if small_size0, impossible. First while if small too big moves max small to large. Fine.

Now, performance of cleaning at median: We clean both heaps every window. This may pop inactive entries. Total pops O(n). But while loops check top each iteration. Fine. However, in each window we do two while checks even if top active; constant.

Could optimize by not cleaning large at median for odd? Need large not used. But for even. Not necessary.

Potential issue: The function annotation `list[float]` requires Python 3.9+. User says Python 3.11+. Fine.

Need final answer only code block. No extra text. Good.

Let's consider if there is a simpler and possibly faster implementation using two heaps with lazy deletion but without side array by using counts? Our side array is fine.

Let's maybe include a final cross-order safeguard? It might not be needed and could add overhead. But if there is any overlooked case, safeguard helps. Could add after rebalance:
```
while small and large and -small[0][0] > large[0][0]:
    # clean tops first
    ...
```
But cleaning and swapping could be tricky with inactive. We can clean both before. If inversion, pop active small max and large min, swap. Update side. Sizes unchanged. This loop should run at most once? Could run while. It would ensure partition. But our add logic already ensures. Adding safeguard may protect against bugs but could also cause infinite? No. However, if there are multiple inversions due to some issue, loop. But with correct logic, condition never true. The check itself costs two comparisons per window. Not huge. But code complexity. I think no need.

Let's double-check add logic when small nonempty but small top active, but large may have active values smaller than small top due to previous removal? We argued removal preserves. Let's formalize invariant: all active in small <= all active in large. Initially true. Removal: if remove from small, remaining small subset, max <= old max <= min large. If remove all small, small empty. If remove from large, min large may increase or large empty; remaining large subset, min >= old min >= max small. True. Add: if small nonempty, compare x to max small. If x<=max small, add to small: new max small = max(old max, x) <= old max <= min large (if large nonempty). If large empty, true. If x>max small, add large: new min large = min(old min, x). Since x>max small and old min>=max small, new min >? >= max small. True. If small empty: if large empty, add small true. If large nonempty, compare x to min large. If x<=min large, add small: max small=x<=min large. If x>min large, add large: new min large=min(old min,x)=old min (since x>old min) >=? small empty. True. So invariant holds. Rebalance moves: first move max small to large. Before move max small <= min large. After removing max from small, new max small <= old max <= min large. Add old max to large: new min large = min(old min, old max). Since old max <= old min, new min = old max. Need new max small <= new min large? new max small <= old max = new min. True. Second move min large to small: before min large >= max small. Remove min large, new min large >= old min >= max small. Add old min to small: new max small = max(old max, old min). Since old min >= old max, new max=old min. Need new max small <= new min large? old min <= new min large (remaining large min >= old min). True. So invariant preserved. Good.

Now, one more subtlety: In rebalance first while, after moving max small to large, if large had an inactive top smaller than old max, the heap property for active values? We only care active. Inactive ignored. Invariant among active holds. In large heap, inactive entries can be anywhere; when cleaning, pop. Fine.

Now, could `small_size > large_size + 1` and small top after cleaning is active, but there are inactive entries in large with smaller values. We move active max small to large. Partition among active still holds. Later cleaning large may pop inactive. Fine.

Now, code uses `side[old]` for old index. If old was moved and then removed, side current. Good.

Let's consider if we should set `active[i]=True` before removal? We remove old first then set new active. For i>=k, old != i. Good. For k=0 invalid. For k maybe? If k=1, old=i-1. Good.

Potential issue: If k > n, raise before allocating. Good.

Now, let's think about time. 200k iterations, each with while loops. Heap operations: each element pushed once, popped at most once as inactive or moved? Actually an element can be popped and pushed again during rebalance. Could an element be moved many times? Let's analyze worst-case for two heaps with lazy deletion and size rebalancing. Each step add one, remove one. Rebalance may move at most? It could move multiple elements from large to small if large_size much bigger. But after each step, sizes differ by at most? Before step balanced. Remove one side: difference changes by 1. Add one side: difference changes by up to 2. So before rebalance, size difference at most 3? Let's compute target for k fixed. Before step (window size k) balanced: small = ceil(k/2), large=floor(k/2). Remove old from side A: sizes sum k-1, difference maybe. Add new to side B: sum k. Difference from target at most? If remove from small and add to small: small returns target? Actually before small=S, large=L. Remove small -> S-1,L. Add small -> S,L balanced. If remove small add large -> S-1,L+1. Difference large-small = (L+1)-(S-1)=L-S+2. For even k S=L, diff=2. For odd S=L+1, diff=1. If remove large add small -> S+1,L-1. small-large = S-L+2. Even diff2, odd diff3? For odd S=L+1, diff=(L+2)-L? Wait S+1 - (L-1)=S-L+2=1+2=3. So small can exceed large by 3? Target small=large+1. Difference small-large=3 means small too big by2. Rebalance first while moves one: diff1 target. So at most one move. If remove large add large -> S,L balanced. If remove small add small balanced. So at most one move per step? For odd remove large add small: before S=L+1. Remove large -> S,L-1. Add small -> S+1,L-1. small-large = (L+2)-(L-1)=3. First while: move one small to large -> S,L. Now small=large, but target odd small=large+1. Wait k odd target small=large+1. After move, small=S=L+1? Let's plug L=1 S=2 k3. Remove large -> small2 large0. Add small -> small3 large0. diff3. Move one -> small2 large1 target yes. One move. Good. If remove small add large for odd: before S=L+1. Remove small -> S-1=L, large L. Add large -> small L, large L+1. large>small by1. Second while moves one large to small -> small L+1, large L target. One move. Even similar. So at most one move per step. Great. Total moves O(n). Heap operations O(n log k). Good.

Wait if k changes? fixed. So efficient.

Now, could lazy deletion cause many pops at median each step? Each inactive popped once. Total O(n). Good.

Thus under 2 sec.

Let's maybe include `from heapq import heappush, heappop` and use directly? Aliasing inside function is fine. In code block, import heapq. Use `push = heapq.heappush`. Good.

Now, final answer code block. Ensure no extra text. Use exact function name. Good.

Let's consider if type hint `list[float]` and return `list[float]` okay. Yes.

Potential issue: `out.append((-small[0][0] + large[0][0]) / 2.0)` if values are Decimal? Type float. Fine.

Potential issue: If nums contains ints, `-small[0][0]` int, large int, division float. Odd cast float. Good.

Let's final.
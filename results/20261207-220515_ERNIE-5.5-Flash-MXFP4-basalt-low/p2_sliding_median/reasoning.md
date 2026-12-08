We need answer with single python code block complete solution. Need implement sliding_median efficient n=200k k=1000 under 2 sec stdlib. Need robust. Need no tests etc. Need think algorithm.

We need produce function only? likely imports. Need standard library.

Sliding median with two heaps and lazy deletion or sorted list with bisect? n=200k k=1000. Python bisect list insertion/deletion O(k) per window = 200M shifts maybe too slow? Actually 200k*1000 ~200M C memmove maybe perhaps ~0.2? But Python list insertion/deletion in C, 200M elements ~1.6GB memory movement, maybe okay under 2 sec? But also bisect. Two heaps with lazy deletion O(log n) each, 200k*log ~ maybe 0.5 sec. Need implement carefully.

We need return floats. For odd median float. For even mean.

Use two heaps maxheap lower (negatives), minheap upper. Lazy deletion dict counts. Rebalance. Sliding window add new, remove outgoing. Need handle duplicates and lazy deletion. n=200k k=1000. Could use two heaps with lazy deletion. Need ensure heaps sizes logical. Implementation details.

Alternative use sortedcontainers not allowed. Could implement Fenwick over compressed values? Values floats arbitrary, compression all nums O(n log n), then Fenwick order statistics O(log n) per window, 200k*log 200k ~ maybe fine. But heaps simpler.

Need be very careful with lazy deletion and rebalancing.

Approach:
- if invalid raise ValueError.
- if k == len(nums)? works.
- Initialize heaps empty, delayed dict counts.
- add first k elements using add function maintaining sizes.
- For each window, clean tops, median.
- remove nums[i-k], add nums[i].
Need functions nested for speed? Function calls overhead okay 400k. Could inline? Fine.

Data structures:
lower = [] max heap via -x
upper = [] min heap
delayed = {} counts of elements removed but still in heap.
lower_size, upper_size logical counts? Or use len(heaps)-pending? Need maintain invariant len(lower) == len(upper) or +1. With lazy deletion, physical sizes include stale. We can track logical sizes lsize, usize. Or use prune and compare len? Better track counts.

Define add(num):
 if lsize == 0 or num <= -lower[0]? But lower top may be stale. Need clean before compare. Use prune before accessing top. Or maintain invariant and clean.
 Standard:
 if lsize > usize: # lower has extra, push to upper
    heappush(upper, num); usize +=1
 else:
    heappush(lower, -num); lsize +=1
Then rebalance? This simple alternating based on sizes ensures lsize-usize 0/1 but may violate max lower <= min upper because we don't compare. Need push into appropriate heap based on value then rebalance.

Standard with lazy:
def add(x):
  if lsize == 0 or x <= get_lower_top():
      heappush(lower,-x); lsize+=1
  else:
      heappush(upper,x); usize+=1
  balance()

But get top must prune. balance:
 if lsize > usize +1:
   move from lower to upper
 elif usize > lsize:
   move upper to lower
Need prune before moving and after.

remove(x):
 delayed[x]=...; if x <= get_lower_top? But top may change. Standard determines which heap contains x by comparing to current lower top before removal. Since x is in one heap. If x <= lower_top then lsize-- else usize--. But with lazy and top stale, clean first. However if x equals top and duplicates, okay. Then balance.
But issue: after marking delayed, if x is lower top, logical size decrement. The actual heap still contains. Later prune.

Prune:
 while lower and delayed.get(-lower[0],0)>0:
   val=-lower[0]; decrement; heappop
 similarly upper.
Need clean both before top access and before median.

Balance:
 prune lower/upper maybe.
 if lsize > usize+1:
   # move smallest from upper? Wait lower has too many, move max lower to upper.
   prune lower; val=-heappop(lower); lsize--; push upper val; usize++; prune upper? 
 elif usize > lsize:
   prune upper; val=heappop(upper); usize--; push lower -val; lsize++; prune lower.
But after moving, stale top in destination? push valid. Need prune source before pop. Good.
Could call prune at start.

Potential issue remove determines heap by x <= lower_top after prune. If lower empty? k>=1 and before removal window size k, after add? We remove then add or add then remove. We can maintain size k. At removal time heaps nonempty. lower maybe empty if k? Invariant lower has at least ceil(k/2) logical, for k>=1 lower nonempty. But stale physical maybe. prune.

Ordering of slide: For i from k to n-1:
  remove(nums[i-k])
  add(nums[i])
  compute median.
At start after initial k, compute for first window before loop. Or loop and compute after each slide. Need output length n-k+1. Initialize result with median initial then slide.

But remove before add can temporarily size k-1; balance after remove may make lower/upper sizes for k-1. Then add. Fine. Or add then remove. Either.

Need median:
 prune both.
 if k odd: float(-lower[0]) (since lower has one extra)
 else: ( -lower[0] + upper[0] ) / 2.0
Need ensure lower top valid. For even k, lsize==usize. For odd, lsize=usize+1.

Need test mentally duplicates and lazy.

Let's simulate simple [1,2,3], k=2:
init add1: lsize0 -> lower [ -1], l=1,u=0 balance no.
add2: lower top1, x2>1 -> upper[2], u=1 balance equal.
median (1+2)/2=1.5.
slide remove1: prune; lower top1, x<=1 => l-- (0), delayed1. balance: l0,u1 -> move upper2 to lower: prune upper (top2 valid), pop2 u0, push lower -2 l1. Now lower has stale -1 and -2? physical lower [-2,-1]? Actually heappop? Wait lower had [-1], delayed1. l=0. balance usize>l => pop upper2, push lower -2. lower physical [-2,-1] (heap). l=1. delayed1 remains.
add3: prune lower top? top -2 valid. x3 >2 -> upper[3], u1. balance equal. median lower top2, upper3 =>2.5. But actual window [2,3] median2.5. stale1 in lower not top. good.
Next remove2: prune lower top2 valid. x2<=2 l--0 delayed2. balance u1>l move upper3 to lower. prune upper top3 pop, push lower -3. lower physical [-3,-2,-1]? l1. add4 -> upper4. median (3+4)/2=3.5. stale lower top? top -3 valid. good.

Need issue remove x when lower top stale and x belongs upper but x <= stale lower top? We prune before compare, so top valid. But what if x itself is stale? We only remove current window elements, each has one live occurrence. Could there be delayed count for x from previous removal and current x same value; delayed count >0. We mark another. Determine heap by value relative to lower top. If equal to lower top, goes lower. If there are duplicates across heaps, any matching value can be considered in lower if x <= top. Standard works because heaps partition multiset by value with lower <= upper. If x == lower top, in lower. If x < top lower. If x > top upper. Good.

But with lazy deletion, logical sizes track live counts. The actual heaps contain stale. The partition property for live elements maintained. Good.

Performance: nested functions with dict. 200k* operations. Fine.

Could optimize by using local vars. But answer code only.

Need consider k > len raises. k<1. Type hints list[float]. Return list[float].

Potential issue if nums contains NaN? Comparisons weird. Not specified. Ignore.

Could implement with sorted list using bisect and maybe simpler. But heaps robust.

Let's further verify balance with lazy and stale top. Need prune at beginning of balance. But if lsize > usize+1, we prune lower. Then pop lower. But what if lower physical top stale and delayed count; prune removes. Good. After pop, lsize--. Push to upper. But upper may have stale top; no need until next prune. However if upper top stale and we push, okay. At median prune.

When usize > lsize, prune upper then pop. Good.

Add function: Need get lower top after prune. If lsize==0 use lower. But if lsize>0, prune lower. Compare. If x <= top. Then push. Then balance. But balance may prune. Fine.

Remove: prune lower before compare. But if lsize==0? Not possible with k>=1 before removal? At slide after initial, window size k>=1. If k=1, before remove lsize=1. after remove l=0. balance. Then add. Fine. If remove called when lsize=0? no. But robust maybe if lsize==0 then usize--. But not needed. Could handle.

Need compute initial median after adding first k. But add uses balance each time. Good.

Potential performance of prune called many times. Each stale element popped once. But prune called at each operation and may scan top only. Fine.

Let's estimate 200k, k=1000. Each slide remove+add, each with prune and balance. ~400k operations, each heap push/pop log1000 ~10. Python ~ maybe 0.5-1 sec. Good.

Need final code block only. No tests. Could include import heapq.

Let's craft final:

import heapq
from typing import List? Use list[float] per prompt. Python 3.11.

def sliding_median(nums: list[float], k: int) -> list[float]:
    n=len(nums)
    if k<1 or k>n: raise ValueError(...)
    lower=[] # max
    upper=[]
    delayed={}
    lsize=usize=0

    def prune():
       nonlocal? no need
       while lower:
          v=-lower[0]
          c=delayed.get(v)
          if c:
             if c==1: del delayed[v]
             else: delayed[v]=c-1
             heapq.heappop(lower)
          else: break
       while upper:
          v=upper[0]
          c=delayed.get(v)
          ...
    def add(x):
       nonlocal lsize,usize
       prune()
       if lsize==0:
          heapq.heappush(lower,-x); lsize+=1
       else:
          top=-lower[0] # lower pruned
          if x<=top: push lower
          else push upper
       # balance
       if lsize > usize+1:
          prune()
          v=-heapq.heappop(lower); lsize-=1
          heapq.heappush(upper,v); usize+=1
       elif usize>lsize:
          prune()
          v=heapq.heappop(upper); usize-=1
          heapq.heappush(lower,-v); lsize+=1
    def remove(x):
       nonlocal lsize,usize
       prune()
       if lsize and x <= -lower[0]:
           lsize-=1
       else:
           usize-=1
       delayed[x]=delayed.get(x,0)+1
       # balance
       if lsize > usize+1:
          prune()
          v=-heapq.heappop(lower); lsize-=1
          heapq.heappush(upper,v); usize+=1
       elif usize>lsize:
          prune()
          v=heapq.heappop(upper); usize-=1
          heapq.heappush(lower,-v); lsize+=1

But note in remove, we decrement logical size before marking delayed. If x is lower top and there are stale duplicates, delayed count increments. Fine. But prune at start may remove stale. Then compare. Good.

However balance after remove: if lsize > usize+1, prune lower. But we just marked x delayed; if x was lower top, prune will remove it immediately. Then pop next. Good. If x not top, stale remains.

Potential bug: In remove, if lsize=0 and x <=? else usize--. For k=1 after remove lsize maybe1. okay. If lsize=0 but usize>0, else. Fine.

Need after initial add, compute median. Define median:
    def get_median():
       prune()
       if k%2:
          return float(-lower[0])
       return (-lower[0]+upper[0])/2.0
But k fixed. For even, lower and upper nonempty. k>=2. For k=1 odd.

Potential issue prune uses delayed.get(v) where v float. Dict with float keys. Duplicates exact same float objects values. Fine. -0.0 equals 0.0. okay.

Need output floats. For odd float(-lower[0]) returns float. For even division returns float.

Let's test with k=1. init add first. median. slide remove old, add new. remove: prune, lsize1, x<=top (equal) lsize0 delayed. balance: lsize0 usize0 no. add new: prune lower may pop old delayed, lower empty. lsize0 push. median. good.

Potential issue add balance only one rebalance enough? Starting invariant lsize/usize differ <=1. Add can make diff 2 or -? If add to lower when equal -> l=usize+1 okay. If add to upper when l=usize+1? x>top -> upper, usize+1 => equal. If add to lower when l=usize? l+1 diff1. If add to upper when usize>l? Could usize>l only? invariant no. So one rebalance enough. Remove similarly.

But with lazy, logical sizes maintained. Good.

Could optimize by not calling prune at start add and remove separately? fine.

Need final answer single code block. The instruction says "Reply with a single ```python code block containing complete solution. No tests..." So final only code block.

Let's consider if type hint list[float] and nums may contain ints, okay.

Potential hidden performance issue: nested function nonlocal and dict. Fine.

Let's maybe improve by avoiding repeated code? Not needed.

Let's thoroughly verify with random small mentally or derive. Could there be a bug due to delayed count and determining heap in remove after prune but before marking. Suppose x is in upper but lower top has same value due to duplicate and x<=top, we decrement lower. But live multiset partition allows assigning equal duplicate to lower. If lower logical count includes that value? If x in upper physically but same value, decrement lower logical count even though the live occurrence in lower may be a different duplicate. Since values equal, partition remains valid. The stale upper occurrence remains and delayed count for value increments; eventually prune may remove an occurrence from lower or upper depending top. Counts total delayed equals removed live occurrences. Logical sizes decremented one. The actual heaps contain all live+stale. If we decrement lower but mark delayed, prune may remove from upper first if top stale? But delayed count is by value not heap-specific. Could prune remove a live occurrence instead of stale? It only removes top if delayed count>0. If there are duplicates and delayed count>0, top occurrence is considered stale. But if we assigned
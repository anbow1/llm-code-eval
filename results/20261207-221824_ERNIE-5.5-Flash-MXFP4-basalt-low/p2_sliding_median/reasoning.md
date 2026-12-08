We need answer only code block. Need implement efficient sliding median. Need reason. Standard library. n=200k k=1000 need under 2 sec. Need choose data structure. Two heaps with lazy deletion O(n log k) likely fine in Python? 200k*log1000 ~2M operations maybe okay under 2 sec perhaps. But heaps with lazy deletion and dict counts. Need handle floats and even median.

Alternative use sorted list with bisect insort O(k) per window = 200M shifts for k=1000, too slow. Two heaps O(log k) ~ okay. Need robust duplicates and lazy deletion.

Implement SlidingMedian with maxheap (neg) lower, minheap upper, delayed dict, lower_size upper_size? Standard.

Need ensure median retrieval after pruning. k fixed. Add new, remove old. Rebalance. For even median average of max lower and min upper. Return float.

Potential performance optimize. n=200k, k=1000. Heaps with lazy deletion. Need be careful.

Let's design class or nested functions.

State:
low = [] max heap negatives
high = [] min heap
delayed = {} counts of values to remove
low_size, high_size = 0,0 (sizes excluding delayed? Standard counts include valid elements? Let's define sizes number of valid elements in each heap, excluding delayed entries. When remove, increment delayed and decrement size of heap where value belongs? Standard algorithm:
def prune(heap):
 while heap and delayed.get(heap[0],0):
   val = -heap[0] if max else heap[0]
   delayed[val]-=1...
   heappop
def balance:
 if low_size > high_size+1: move low top to high; low_size--; high_size++
 elif low_size < high_size: move high top to low...
But when remove arbitrary value, need know which heap it belongs to. Standard Leetcode uses delayed and sizes, remove increments delayed[num], if num <= low[0]? But low top may be delayed. Better determine by comparing? Standard:
def remove(num):
 delayed[num]+=1
 if num <= low[0]: low_size -=1
 else: high_size -=1
 if num == low[0]: prune(low)
But low[0] valid after prune. If low empty? k>=1 and before removal size k. Fine.
When adding:
 if low empty or num <= low[0]: heappush(low,-num); low_size++
 else high...
 balance.
But if low[0] delayed? prune before compare.

Alternative avoid size bookkeeping by using sorted containers unavailable. Heaps.

Need process initial k then slide. Could add first k with add, then append median, then for i in range(k,n): remove nums[i-k], add nums[i], append median. Need median after each.

Potential issue when remove value equals low[0], prune. If delayed top and low_size decrement. Good.

Let's verify algorithm.

Functions:
def prune(h, is_max):
 while h:
   v = -h[0] if is_max else h[[0]
   c=delayed.get(v,0)
   if c:
      if c==1: del delayed[v] else delayed[v]=c-1
      heappop(h)
   else: break

def add(num):
 if not low or num <= -low[0]: # Need prune low first? low top valid usually after balance/prune. But delayed may at top. We can prune before.
   heappush(low,-num); low_size +=1
 else ...
 balance()

def remove(num):
 delayed[num]=...+1
 # Need decide heap. Use valid low top after prune.
 prune(low, True)
 if low and num <= -low[0]:
    low_size -=1
    if num == -low[0]: prune(low, True) # optional
 else:
    high_size -=1
    # if num == high[0] prune high maybe
 # balance maybe after add.
But if low empty? before removal size k>=1; after? If k=1 low has one. Fine. If low top delayed? pruned. If num belongs high but low top maybe? compare works because all low <= all high (valid). If num <= low top then low else high. If num equals boundary, either. Standard.

Balance:
if low_size > high_size +1:
  prune low; val=-heappop(low); low_size--; heappush(high,val); high_size++
elif low_size < high_size:
  prune high; val=heappop(high); high_size--; heappush(low,-val); low_size++
Need prune before pop. Also after moving, top may delayed but median function prunes.

Median:
prune low; prune high
if k odd: return float(-low[0])
else: return (-low[0] + high[0]) / 2.0
Need k fixed.

But subtle: remove uses low top after prune, but if low_size maybe 0? k=1 and removing only element, low_size=1 before. okay. For k>1.

Could optimize by not class, nested functions with nonlocal. Function call overhead okay. 200k.

Need ensure no input/print. Only code block.

Let's test mentally with duplicates.

Example nums [1,2,3], k=2:
add1 low[-1], sizes1,0 balance no. add2 >1 high[2], sizes1,1. median (1+2)/2.
slide remove1: delayed1=1; prune low top1 -> remove, low_size-- from1 to0. compare done after prune? In remove code if prune before compare, low empty then else high_size-- incorrectly! Need determine before pruning or handle. Standard remove increments, then if num <= low[0] low_size--, if num==low[0] prune. Do not prune before compare if it removes low top and empties. But if low top delayed from previous, compare could wrong. However we can prune before compare only if low_size >? Need preserve. Better determine using current valid top before removal, but if top delayed, prune. If after prune low empty, then num must be in high? In example before removal low_size=1 high=1, low top=1 valid. We shouldn't prune before compare? It is valid. If delayed top, prune. But if low_size=1 and top delayed? Could that happen? delayed entries are not counted in low_size, so if low_size=1 there is one valid element but top may be delayed with smaller value. Prune would remove delayed and reveal valid, not empty. If low_size=0, low may contain delayed only; but before removal total k>=1, high has valid. Then num in high. So can prune before compare; if low empty after prune, go high. In example low_size=1, prune doesn't remove valid 1. low not empty. okay.

But remove code after prune:
if low and num <= -low[0]: low_size--; if num == -low[0]: prune
else high_size--
Works.

What if num in low but not top, low_size--. fine.
What if num in high but equals low top? impossible valid low<=high and if equal could be in either. If equal and we choose low, high still has equal. Sizes adjust. Fine.

Need balance after remove and add. In sliding, call remove then add then balance? add includes balance. But after remove before add sizes may be imbalanced; add's balance handles final. However add's decision uses low top after remove; if low empty and high has elements, add puts in low. Fine. But if remove left low_size > high+1, add may add to high or low then balance. okay. But add uses low top; if low empty but high not, condition not low true. good.

Potential issue delayed dict and heap top when add compares to -low[0] without pruning. If low top delayed, comparison may misclassify. Need prune low at start add. But if low empty after prune and high nonempty, add low. Good. Similarly high top delayed only matters balance/median; add doesn't compare high. Balance prune.

Implement add:
prune(low, True)
if not low or num <= -low[0]:
 ...
else high...
balance()

But prune low before add could remove delayed top. If low_size=0 and low has delayed, prune empties. okay.

Remove:
delayed[num]...
prune(low, True)
if low and num <= -low[0]:
 low_size -=1
 if num == -low[0]: prune(low, True)
else:
 high_size -=1
 if high and num == high[0]: prune(high, False) # optional
No balance here.

But if low empty and high empty? not before removal.

Median prune both.

Let's test k=1:
add first: low [x], low_size1 high0 median x.
slide remove x: delayed x; prune low removes, low_size0. low empty -> else high_size-- from0 to -1! Bug. For k=1, after removing low top and low empty, num was low, but our if after prune sees low false and goes high. Need determine before prune or handle low_size. Standard remove should decide based on num <= low[0] before pruning, but if low top delayed issue. Could capture was_low before prune using current low top after maybe delayed. For k=1 no delayed before. So do not prune before compare? But delayed top issue. Alternative decide using sizes and value with a function that prunes but remembers if low had valid? Hmm.

Simpler remove:
delayed[num]++
# decide using current valid low top, but if low top delayed, prune. Need know if num belongs low even if low becomes empty. We can check low_size and high_size? If low_size ==0 then high. Else if high_size==0 then low. Else compare with valid low top after pruning. For k=1 low_size=1 high=0 -> low. Good.
prune(low)
if low_size == 0:
  high_size -=1
elif high_size ==0:
  low_size -=1
else:
  if num <= -low[0]: low_size--; if num==... prune
  else high_size--
But if low_size>0, high_size=0, num must low. good.
If low_size=0 high>0 high.
If both >0 compare.
What if low_size>0 but low top delayed and after prune low still valid. okay.
Need if low_size==0 but num maybe low delayed? low_size counts valid, so no valid low; num must high. good.

Alternatively standard uses if num <= low[0] before any prune and only prune if equal. Delayed top less than num could cause misclassify if num high but delayed low top smaller. Example low top delayed 1, valid low 5, high 10, remove 10. num<=1 false -> high correct. If delayed top 100? maxheap top is largest; delayed could be > valid? low contains values <= high, delayed arbitrary. If delayed top 100 and valid low 5, remove high 10: num<=100 true incorrectly low. So need prune before compare when both nonempty. Our size conditions handle.

After deciding low and decrement, if num == valid low top prune. If num not top, delayed remains. Good.
If high and num==high top prune optional.

Balance uses sizes.

Let's test k=1 sequence:
add 5 low_size1. median.
remove5: delayed; prune low removes; low_size? We need decrement based on pre-prune size. Our code:
prune(low) before decision would empty. Need capture low_size before prune? Use if low_size==0 etc after prune fails. So don't prune before size check. Do:
if low_size == 0: high...
elif high_size == 0: low...
else:
   prune(low)
   if num <= -low[0] ...
But if low_size>0 high_size=0, no need prune. low_size--. Then if num == low[0] prune. For k1 low top valid. good.
If low_size=0 high>0, high--.
If both >0, prune low then compare. If low becomes? low_size>0 ensures valid remains. good.
What if high_size=0 but low top delayed and num high? impossible high none. num low.
So remove:
delayed...
if low_size == 0:
    high_size -= 1
    if high and num == high[0]: prune(high)
elif high_size == 0:
    low_size -= 1
    if num == -low[0]: prune(low)
else:
    prune(low)
    if num <= -low[0]:
       low_size -=1
       if num == -low[0]: prune(low)
    else:
       high_size -=1
       if high and num == high[0]: prune(high)
But in both >0, after prune low, if num in high and high top delayed not equal, no prune. fine.
Could high top delayed and num==high[0] but delayed? if num equals delayed top, prune removes. okay.

Add with prune low. But if low_size=0 and low has delayed, prune empties. good.
Balance:
if low_size > high_size+1:
   prune(low)
   val=-heappop(low); low_size--; heappush(high,val); high_size++
elif low_size < high_size:
   prune(high)
   val=heappop(high); high_size--; heappush(low,-val); low_size++
Need if low empty? condition low_size>... false if 0. high condition if high_size>low. high nonempty valid. okay.

Median:
prune low/high. For even k, low_size should = high_size = k/2. For odd low_size=high+1. Return.

Potential performance: prune called many times but while loops total delayed removals O(n). Function calls. Fine.

Could use local variables for speed. Nested functions with nonlocal. 200k, okay.

Need return list floats. For odd median float(-low[0]) (if input float). For even /2.0.

Validation: if k<1 or k>len(nums): raise ValueError. Note len(nums)=0 and k? k>0 >0 true. Good.

Need only code. No tests. Use from heapq import heappush, heappop.

Let's consider if nums contains nan? Not specified. Comparisons with nan weird. Ignore.

Potential issue with float values and dict keys. fine.

Let's maybe implement iterative with local aliases for speed. But nested functions nonlocal overhead okay. 200k* maybe 2 sec. Python 200k log1000 ~ maybe 0.5s. Good.

Let's produce code.

Need be complete solution. Could define helper functions inside sliding_median. Use list.

Let's write:

def sliding_median(nums: list[float], k: int) -> list[float]:
    n=len(nums)
    if k<1 or k>n: raise ValueError
    low=[]; high=[]; delayed={}
    low_size=high_size=0

    def prune(heap, is_max):
       nonlocal? delayed mutate no nonlocal needed except no reassign. 
       while heap:
          v = -heap[0] if is_max else heap[0]
          c=delayed.get(v)
          if c:
             if c==1: del delayed[v]
             else: delayed[v]=c-1
             heappop(heap)
          else: break

    def add(num):
       nonlocal low_size, high_size
       prune(low, True)
       if not low or num <= -low[0]:
          heappush(low,-num); low_size +=1
       else:
          heappush(high,num); high_size +=1
       balance()

    def remove(num):
       nonlocal low_size, high_size
       delayed[num]=delayed.get(num,0)+1
       if low_size ==0:
          high_size -=1
          if high and num == high[0]: prune(high,False)
       elif high_size ==0:
          low_size -=1
          if num == -low[0]: prune(low,True)
       else:
          prune(low,True)
          if num <= -low[0]:
             low_size -=1
             if num == -low[0]: prune(low,True)
          else:
             high_size -=1
             if high and num == high[0]: prune(high,False)

    def balance():
       nonlocal low_size, high_size
       if low_size > high_size +1:
          prune(low,True)
          val=-heappop(low)
          low_size -=1
          heappush(high,val)
          high_size +=1
       elif low_size < high_size:
          prune(high,False)
          val=heappop(high)
          high_size -=1
          heappush(low,-val)
          low_size +=1

    def median():
       prune(low,True); prune(high,False)
       if k &1:
          return float(-low[0])
       return (-low[0] + high[0]) / 2.0

    for i in range(k): add(nums[i])
    res=[median()]
    for i in range(k,n):
       remove(nums[i-k])
       add(nums[i])
       res.append(median())
    return res

Need check remove when both sizes >0 and prune low might remove delayed top. If low_size>0 valid remains. compare. Good.
But after remove if low_size becomes 0 and high_size >0, add will prune low (empty) and put in low because not low. balance. good.
If remove high and high_size becomes0, add maybe low etc.

Potential bug: In remove both >0, if num in high but high top delayed and num==high[0]? We check after decrement. If high top delayed with same num, prune. If high top delayed different, no. fine.
Potential bug: delayed entries for values in heap that later become top after moving. prune handles.

Let's test a tricky sequence manually:
nums [1,2,3,4], k=2.
add1 low[-1] ls1 hs0
add2 high[2] ls1 hs1 med1.5
slide remove1: delayed1; ls1 hs1 both; prune low top1 valid; num<=1 true ls0; num==top prune removes. add3: prune low empty; not low -> push low -3 ls1; balance ls1 hs1 (high2) med(3+2)/2=2.5 correct window [2,3].
remove2: delayed2; ls1 hs1; prune low top3; num<=3 true ls0; num!=3. add4: low empty push4 ls1; balance ls1 hs1 high2. median(4+2)/2=3 correct [3,4].
Good.

Duplicates:
[1,1,1], k2. add1 low; add1 <= low top -> low both ls2 hs0 balance move one to high: low[-1], high[1], ls1 hs1 med1. remove first1: delayed; both; prune low top1 valid; num<=1 ls0; prune removes. add third1: low empty push low ls1; balance ls1 hs1 high1 med1. good.

Potential performance of prune at add before every insertion. It may scan delayed top. Total okay.

Now final code block only.
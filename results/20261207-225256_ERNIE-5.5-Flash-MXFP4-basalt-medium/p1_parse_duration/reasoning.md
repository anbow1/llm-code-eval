Let me analyze the requirements carefully.

Write `parse_duration(s: str) -> int` that converts a duration string to total seconds.

Rules:
- A part is `<non-negative integer><unit>` with NO space between number and unit. Units: d (86400 s), h, m, s. Lowercase only.
- Units must appear in the order d, h, m, s. Each unit at most once. Any subset allowed.
- Parts may be written together ("1h30m") or separated by one or more spaces ("1h 30m"). Leading/trailing whitespace allowed.
- No normalization: "90m" is valid (5400).
- Anything else raises ValueError: empty or blank string, unknown unit, wrong order, repeated unit, missing number, number without unit, decimals, signs, uppercase units, other separators.

Let me think about the parsing strategy.

1. Strip leading/trailing whitespace.
2. If empty after strip → ValueError.
3. We need to handle internal separators: one or more spaces. Other separators (tabs? commas?) → ValueError. Wait, "other separators" raise ValueError. So only spaces are allowed as separators between parts. Let me think — whitespace like tabs? The spec says "separated by one or more spaces". "Leading/trailing whitespace is allowed." So leading/trailing whitespace could include tabs and newlines. But internal separators must be spaces only? Let me re-read.

"Parts may be written together ("1h30m") or separated by one or more spaces ("1h 30m"). Leading/trailing whitespace is allowed."

"other separators" raise ValueError.

So internal separators: spaces only. Other characters as separators (like tabs, commas, etc.) inside → ValueError.

Hmm, but if I strip leading/trailing whitespace with `.strip()`, that removes tabs/newlines at the ends. That's fine.

For internal splitting, I should split on spaces. Let me think about the cleanest approach.

Approach: Use regex to match the entire string.

The pattern for a single part: `([0-9]+)([dhms])`.

Parts can be concatenated or separated by one or more spaces.

Let me build a regex:

```
^\s* part (\s+ part)* \s*$
```

where part = `\d+[dhms]`.

But I also need to enforce order and uniqueness. That's easier to do in code after extracting parts.

Let me think. I'll strip the string first. Then check it's non-empty.

Actually, let me be careful with what counts as whitespace for leading/trailing vs internal.

Let me use a full-match regex approach. After stripping, the string should match:

```
part(\s+part)*
```

Wait but internal separators must be spaces only, not general whitespace. If I use `\s+` internally, that would allow tabs as internal separators, which should raise ValueError.

Hmm, but after stripping leading/trailing, if there's a tab in the middle like "1h\t30m", should that be an error? The spec says parts separated by "one or more spaces" and "other separators" raise ValueError. A tab is arguably "other separator". So "1h\t30m" should raise ValueError.

But wait — leading/trailing whitespace is allowed, which could include tabs. So " \t1h30m\t " should be valid (strip removes them). But "1h\t30m" internal tab → error.

So I should:
1. Strip leading/trailing whitespace (any whitespace).
2. Internally, split only on spaces (0x20), and each separator run must be one or more spaces.

Let me design the regex for internal matching after strip:

part = `[0-9]+[dhms]`
Internal separator = ` +` (one or more literal spaces).

Full pattern: `part( +part)*`

Let me verify: "1h30m" → part "1h" then "30m" with no separator (the `( +part)*` with zero repetitions... wait no). Hmm, "1h30m" is "1h" immediately followed by "30m" with NO space. So the pattern `part( +part)*` requires at least one space between parts. That doesn't handle concatenation.

I need: parts can be separated by zero or more... no. Let me reconsider. Between two parts, the separator is either nothing (concatenated) or one-or-more spaces. But "other separators" not allowed.

So separator between parts = ` *` (zero or more spaces)? But then "1h  30m" (two spaces) is fine, "1h30m" (zero spaces) fine. But what about a single space being required vs optional — it's optional.

Wait, but if separator is ` *` (zero or more spaces), then the whole thing is just `part( *part)*`. But this would also match... hmm, actually the issue is that `part` = `[0-9]+[dhms]` and the number is greedy. Let me think about "1h 30m": part1 = "1h", then ` *` matches " ", then part2 = "30m". Good.

But actually there's ambiguity: could `[0-9]+` in part consume across... no, because after digits must come a unit letter, and space is not a digit or unit.

Let me just use: `^[0-9]+[dhms]( *[0-9]+[dhms])*$` after stripping.

Wait, but this allows zero spaces between parts (concatenation) and one-or-more spaces. Good. And it disallows tabs internally because ` ` is literal space only. And leading/trailing already stripped.

Hmm, but wait: what about the strip? If I strip with `.strip()`, it removes all leading/trailing whitespace including spaces, tabs, newlines. Then internal check with the regex. But consider "1h 30m " → strip → "1h 30m" → matches. Good. Consider " 1h30m" → "1h30m" → matches. Good.

Consider "1h  30m" (internal double space) → after strip still "1h  30m" → ` *` matches two spaces → good.

Consider "1h\t30m" → strip doesn't remove internal tab → regex ` *` won't match tab → no match → ValueError. Good.

Now, one concern: the regex `[0-9]+` — leading zeros allowed? "007s" → 7 seconds. The spec says non-negative integer. Leading zeros... "007" is a non-negative integer representation. I think it's fine to allow. The spec doesn't prohibit leading zeros. I'll allow them. int("007") = 7.

Now what about a number without unit like "30" → after strip "30" → regex requires a unit → no match → ValueError. Good.

Number with decimal "1.5h" → "." not matched → ValueError. Good.

Sign "+1h" or "-1h" → not matched → ValueError. Good.

Uppercase "1H" → not in [dhms] → ValueError. Good.

Unknown unit "1w" → not matched → ValueError. Good.

Empty "" → strip → "" → I check empty → ValueError. Also regex wouldn't match empty anyway (requires at least one part). But let me explicitly handle blank.

Now after matching, I extract all parts with `re.findall(r'([0-9]+)([dhms])', s)` and then validate order and uniqueness.

Order enforcement: units must appear in order d, h, m, s, each at most once. So the sequence of units extracted must be a strictly increasing subsequence of ['d','h','m','s'] (in terms of index). Let me define order index: d=0, h=1, m=2, s=3. The extracted units' indices must be strictly increasing (which also guarantees uniqueness and correct order).

Let me verify: "1d4s" → units ['d','s'] → indices [0,3] strictly increasing → valid. "1h30m" → [1,2] increasing → valid. "90m" → [2] → valid. "1m1h" → [2,1] not increasing → ValueError. "1h1h" → [1,1] not strictly increasing → ValueError (repeated). Good.

Then total = sum(int(num) * factor[unit]).

Let me also double check the full-match: I'll use re.fullmatch or anchor with ^...$. Using `re.fullmatch` is cleaner. But note `$` in Python matches before a trailing newline; `fullmatch` requires the entire string to match, so that's fine. Actually with fullmatch, "1h\n" — but we already stripped. Let me use fullmatch on the stripped string.

Wait, one subtlety: after strip, could there be a trailing newline that strip removed? Yes strip removes it. Good.

Let me also consider: what about internal newline "1h\n30m"? strip won't remove internal. Regex ` *` won't match `\n`. → ValueError. Good, that's "other separator".

Let me also reconsider whether leading/trailing whitespace should allow the string to be all whitespace → blank → ValueError. Yes: strip → "" → empty → ValueError.

Now let me also think: the regex approach with fullmatch and then findall. Actually I can combine: first validate with fullmatch, then findall to extract. Or I could just findall and check that the concatenation reconstructs... but fullmatch is cleaner for validation.

Actually, there's a subtle issue: `re.findall(r'([0-9]+)([dhms])', s)` on a validated string will correctly extract all parts. Since the string is validated to only contain valid parts and space separators, findall gets everything.

Let me write the code.

```python
import re

_UNIT_SECONDS = {'d': 86400, 'h': 3600, 'm': 60, 's': 1}
_UNIT_ORDER = {'d': 0, 'h': 1, 'm': 2, 's': 3}
_PART = r'[0-9]+[dhms]'
_DURATION_RE = re.compile(rf'{_PART}(?: *{_PART})*')
_PART_RE = re.compile(r'([0-9]+)([dhms])')


def parse_duration(s: str) -> int:
    if not isinstance(s, str):
        raise ValueError("duration must be a string")
    stripped = s.strip()
    if not stripped:
        raise ValueError("empty duration")
    if _DURATION_RE.fullmatch(stripped) is None:
        raise ValueError(f"invalid duration: {s!r}")
    parts = _PART_RE.findall(stripped)
    total = 0
    prev_order = -1
    for num, unit in parts:
        order = _UNIT_ORDER[unit]
        if order <= prev_order:
            raise ValueError(f"units out of order or repeated: {s!r}")
        prev_order = order
        total += int(num) * _UNIT_SECONDS[unit]
    return total
```

Wait, do I need the isinstance check? The signature says s: str. Not required, but harmless. The instructions say no input(), no printing, no tests. Adding isinstance is fine but maybe unnecessary. I'll keep it minimal but it doesn't hurt. Actually, let me keep it since it makes error handling robust. Hmm, but if someone passes non-str, .strip() would fail with AttributeError not ValueError. The spec says "Anything else raises ValueError". "Anything else" refers to invalid string content, not non-string types. I'll keep the isinstance check to be safe and raise ValueError. Actually, let me reconsider — it might be considered over-engineering. But it's defensive and correct. I'll keep it lightweight.

Let me reconsider the regex for potential catastrophic backtracking. `_DURATION_RE = [0-9]+[dhms](?: *[0-9]+[dhms])*`. The ` *` and `[0-9]+` — is there ambiguity? Between parts, ` *` matches spaces, then `[0-9]+`. Since spaces and digits are disjoint character classes, there's no overlap ambiguity. `[0-9]+[dhms]` — digits then a unit letter, disjoint. No catastrophic backtracking. Good.

Let me test mentally a few cases:

"1h30m": strip "1h30m". fullmatch: [0-9]+ = "1", [dhms]="h", then (?: *[0-9]+[dhms])* : " " * matches empty, "30" digits, "m". Full match. findall → [('1','h'),('30','m')]. orders 1,2 increasing. total = 3600 + 1800 = 5400. Good.

"1h 30m": strip "1h 30m". fullmatch: "1h", then " " (one space) "30m". Good. total 5400.

"90m": [('90','m')] → 90*60=5400. Good.

"1d4s": [('1','d'),('4','s')] orders 0,3 → 86400 + 4 = 86404. Good.

"": ValueError.

"   ": strip "" → ValueError.

"1w": fullmatch fails (w not unit) → ValueError.

"1H": fails → ValueError.

"1h1h": fullmatch ok, findall [('1','h'),('1','h')] orders 1,1 → 1<=1 → ValueError. Good.

"1m1h": orders 2,1 → 1<=2 → ValueError. Good.

"30": fullmatch fails (no unit) → ValueError.

"1.5h": fails → ValueError.

"-1h": fails → ValueError.

"1h\t30m": internal tab, ` *` won't match → fullmatch fails → ValueError. Good.

"1h,30m": comma → fails → ValueError.

"1h  30m": two spaces → matches. Good.

Looks solid. 

One more: "1d 2h 3m 4s" → all increasing → 86400 + 7200 + 180 + 4 = 93784. Good.

Edge: leading zeros "007s" → int("007")=7 → 7. Acceptable.

I think this is complete. Let me finalize. The instructions say reply with a single python code block containing the complete solution, no tests, no example usage, no input, no printing. So just the code.

I'll include the `import re` and the function. I'll keep the isinstance check minimal. Actually, let me reconsider whether to include it. The task is about parsing strings; I'll include it as a small guard but it's optional. I'll keep it.

Let me write final.
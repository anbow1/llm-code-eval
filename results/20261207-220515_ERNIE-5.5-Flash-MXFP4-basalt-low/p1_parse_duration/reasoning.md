We need answer code block only. Need implement parse_duration. Need reason carefully. Need output complete solution. Only stdlib. Need parse string. Need no tests. Need function.

We need satisfy strict rules. Need handle spaces between parts, no spaces within part. Leading/trailing whitespace. Parts together or separated by one or more spaces. Need reject empty/blank. Need order d,h,m,s each at most once, subset. Non-negative integer no sign, no decimal. Units lowercase. Anything else ValueError.

Need design parser.

Input s: str. Assume type? Type annotation. If not str? Anything else? Could raise ValueError? Probably if not str, maybe ValueError. But signature str. We can handle.

Whitespace: Python str.isspace? "whitespace" likely spaces? They say spaces. Leading/trailing whitespace allowed. Separators one or more spaces. Should we allow tabs? "whitespace" maybe any whitespace. But "other separators" invalid. Need decide. The spec says spaces specifically, leading/trailing whitespace. Use ' ' only? It says separated by one or more spaces. Leading/trailing whitespace allowed. Could interpret whitespace as spaces. To be strict, only ASCII space U+0020 as separator and trim. Tabs are other separators -> invalid. But "whitespace" often includes tabs. However "other separators" invalid. I'd use only ' ' to be safe? Need parse examples. If input "\t1h" maybe leading whitespace allowed? They said whitespace, not spaces. Hmm.

Rules: "Parts may be written together ... or separated by one or more spaces ... Leading/trailing whitespace is allowed." They distinguish spaces and whitespace. So leading/trailing any whitespace allowed, internal only spaces. But "other separators" invalid. Could allow leading/trailing tabs/newlines via strip() but internal tabs invalid. Need implement.

Need parse with regex perhaps. Pattern for valid entire string:
^\s*(?:(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?)\s*$ but must nonempty and no all empty. However this pattern allows empty due all optional. Need ensure at least one part. Also spaces between parts. If parts together no spaces. If separated by spaces, pattern with optional spaces between each? Need ensure no leading/trailing spaces inside? We trim. Internal spaces only between parts, not within. Could use regex:
^\s*(?:(?P<d>\d+)d)?(?: ?(?P<h>\d+)h)?... but optional spaces before each part could allow leading? after trim no. But if d absent and h present with leading space? trimmed. Need no space between number/unit. Need at least one. But optional spaces between parts: if previous part absent, a space before h after trim impossible except if string starts spaces trimmed. For "1h 30m", after d absent, h present, then optional space before m. Good. But pattern with optional space before each unit after first? Simpler split by spaces? Since no spaces within part. Strip, if empty invalid. Split on ' ' after strip, but multiple spaces produce empty tokens; filter? Need reject? Multiple spaces allowed, so split and ignore empty tokens. But if internal tabs remain in token invalid. Then each token must match \d+[dhms]. Also ensure order and unique. This is straightforward. Leading/trailing whitespace: use s.strip() removes all whitespace. If internal newline? It remains in token and invalid. Multiple spaces: split(' ') yields empties, ignore. But if leading/trailing stripped. What about string "1h  30m": split -> ['1h','','30m']; ignore empties. Good. What about "1h \t30m": strip leaves internal tab, split(' ') -> ['1h','\t30m']; token invalid. Good. What about "1h\t30m" invalid. Good. What about "1h\n30m": invalid. Good.

Need ensure no empty tokens? Multiple spaces allowed, so ignore. But string of only spaces -> strip empty invalid. Good.

Token regex fullmatch r'(\d+)([dhms])'. Python \d matches Unicode digits, but spec non-negative integer likely ASCII digits? "integer" maybe 0-9. Need use [0-9] to reject Arabic digits. Use re.fullmatch(r'([0-9]+)([dhms])', token). int conversion. Need reject huge? Python int handles. Could be enormous but okay. Maybe DoS not concern.

Order: maintain index mapping d=0,h=1,m=2,s=3. For each token, if unit index <= last? Since each at most once and increasing. Initialize last=-1. If idx <= last invalid (repeated or wrong order). Then last=idx. At end total.

Need at least one token. If tokens list empty invalid.

Potential issue: token "01h" valid? Non-negative integer with leading zeros? It says non-negative integer, no prohibition. Valid. int handles. "0d" valid. "00" no unit invalid.

Need no signs decimals uppercase. regex rejects.

Need "1h30m" token? Our split by spaces yields one token "1h30m", regex fullmatch fails because only one unit. But parts may be written together. Ah! Need parse concatenated parts within token. Need not split only by spaces. Need parse sequence of parts with optional spaces between. Could use regex fullmatch on entire trimmed string with optional spaces between parts. Or tokenize by scanning.

Need support "1h30m" as one token containing multiple parts. Need parse parts sequentially, allowing spaces between parts. Need no spaces within part. Approach: trim; parse char by char:
- skip spaces between parts (only ' ').
- parse digits [0-9]+, then unit [dhms].
- after part, next char can be digit (no space) or space then next part, or end.
- If space, skip all spaces; then must be digit or end? trailing already trimmed, but if spaces then end okay? trimmed removes trailing, so no. If after spaces next char not digit invalid.
- If no space and next char not digit/end invalid.
Need order.

Simpler regex fullmatch:
^\s*(?:(?:[0-9]+d)?(?: ?[0-9]+h)?(?: ?[0-9]+m)?(?: ?[0-9]+s)?)\s*$
But issue optional spaces before h when d absent and leading? trimmed. Also allows "1h 30m" yes. Allows "1h30m". Allows "1h  30m"? Pattern only one optional space, not multiple. Need one or more spaces. Use (?: +)? before each subsequent part. But if previous absent? after trim no leading. Pattern:
^\s*(?:(?:[0-9]+d)?(?: +[0-9]+h)?(?: +[0-9]+m)?(?: +[0-9]+s)?)\s*$
This would not allow "1h30m" because h then m with no space? Actually m optional has (?: +...)? requiring spaces if present, so no. Need optional spaces: (?: *...)? but then could allow spaces before first? trimmed. Use (?: ? maybe multiple). Need allow zero or more spaces between parts: (?: *[0-9]+h)? etc. But if d absent and h present after leading spaces trimmed. Pattern with * could allow "1h   30m". Good. But also could allow spaces before h when d absent? after leading trim no. Could allow "1h 30m". Need ensure no spaces within number/unit. Good. But regex with all optional and * may allow empty; check at least one. But also potential ambiguity: "1h 30m" matches. "1h30m" matches. "1h  30m" matches. "1h \t30m" no because * only spaces, tab invalid. Good. But pattern with optional groups and * can match "1h 30m" etc. Need at least one part. Could use re.fullmatch and then check any group. But groups? We can just parse with regex and findall? Pattern with optional spaces and all optional. Need ensure no invalid like "1h 30" fails. Good. But pattern may allow spaces between d and h even if d absent? e.g. " 1h" trimmed. no.

However regex with `(?: *[0-9]+h)?` after d group: if d absent, it can match leading spaces? But we strip. If internal string starts with spaces removed. Fine. But if string "1d 2h" yes. If "1d2h" yes. If "1d  2h" yes. If "1d 2h 3m 4s". Good.

Need at least one part. Could use pattern with named groups and check. But if all optional, empty matches. We can check stripped nonempty and fullmatch. But string of spaces stripped empty. String " " invalid. String "" invalid. If nonempty but pattern all optional? e.g. " " stripped empty. Any nonempty valid chars must match a part. So check stripped.

Potential issue regex `^\s*...\s*$` with \s includes tabs/newlines at ends allowed. Internal only spaces. Good. But if using `re.fullmatch` with \s* at ends, leading/trailing any whitespace. Internal tabs invalid. Good.

But pattern with optional spaces `*` between parts can allow no separator and spaces. Need ensure no leading spaces before first part after \s*? Since \s* greedy can consume all leading. Good. But because groups optional and `*` can match spaces, could there be weird backtracking allowing spaces inside? no.

Let's construct:
_PART = r'(?:[0-9]+[dhms])'
pattern = re.compile(r'^\s*(?:(?:[0-9]+d)?(?: *[0-9]+h)?(?: *[0-9]+m)?(?: *[0-9]+s)?)\s*$')
But this allows "1h 30m" yes. It also allows "1h30m". It allows "1h  30m". It does not allow "1h 30m  " trailing \s*. Good.
But it allows "1h 30m" with spaces before m. Good.
But it also allows "1h 30m" and "1h30m".
Need reject "1h 30m 4" fails.
Need reject "1h 30m 4s" valid.
Need reject "1h 30m 4s " valid.
Need reject "1h 30m 4s 5" fails.
Need reject "1h 30m 4s 5d" wrong order fails because d only first; pattern after s no d.
Need reject repeated.
Need reject uppercase.
Need reject signs decimals.
Need reject "1h 30m 4s 5" no.
Need reject "1h  30m" yes valid.
Need reject "1h\t30m": pattern internal ` *` doesn't match tab, \s* only ends, fails.
Need reject "1h\n30m": fails.
Need reject "1h 30m\n" trailing \s* allows newline. Leading/trailing whitespace allowed. Good.
Need reject "1h 30m \t" trailing allowed? \s* yes. Good.

But wait pattern with optional groups and ` *` can match empty string. We check stripped. But also pattern could match a string with only spaces? stripped empty check. Good.

Need extract total. Could use re.finditer on trimmed? Pattern groups not capturing numbers. We can either use findall on original trimmed with re.finditer(r'([0-9]+)([dhms])') after validation. Since validated entire string, findall returns parts in order. But spaces ignored. Use re.findall. Or parse with pattern groups capturing. Simpler:
m = _DURATION_RE.fullmatch(s)
if not m or not s.strip(): raise ValueError
parts = re.findall(r'([0-9]+)([dhms])', s)
But if s has leading/trailing whitespace, findall okay. It will find parts. Since validated, no invalid. Then order already validated by regex. But need compute. Could rely on regex order. Use mapping.

Potential issue regex allows "1d 2h" but also "1d2h" yes. It enforces order by fixed groups. Good.

Need ensure each unit at most once. Fixed groups.

Need no normalization. int.

Need "0" no unit invalid.

Need if s not str: re.fullmatch expects str; TypeError. Spec anything else raises ValueError? "Anything else raises ValueError" refers string content. Could catch TypeError and raise ValueError. Might be good:
if not isinstance(s, str): raise ValueError
But type annotation. Do.

Need only stdlib re.

Need final code block only. Could include import re and function. No tests. Need complete solution. Use `from typing import`? Not needed.

Let's consider regex subtlety: `^\s*(?:(?:[0-9]+d)?(?: *[0-9]+h)?(?: *[0-9]+m)?(?: *[0-9]+s)?)\s*$` with `re.fullmatch` and `^$` redundant. Use compiled. But note `\s*` at beginning is greedy and can consume spaces that are intended as separator before first part. Fine. But because all groups optional, for string "1h 30m", after h group, m group `(?: *[0-9]+m)?` can match space+30m. Good.

But potential issue: It allows spaces before h even if d absent? Example " 1h" leading \s* consumes. Good. Example "1d 2h": d group matches 1d, h group matches space 2h. Good. Example "1d2h": h group ` *` zero. Good.
Example "1d 2h 3m 4s": all.
Example "1d  2h": ` *` multiple.
Example "1d \t2h": fails.
Example "1d2 h": fails because h group expects digits immediately after optional spaces; after 2 space then h? Actually string "1d2 h": d=1d, h group ` *[0-9]+h` could match "2 h"? It expects digits then h, but there is space between 2 and h, fails. Good.
Example "1d 2 h": fails.
Example "1d2h3m4s": valid.
Example "1d2h3m4s5": fails.
Example "1d2h3m4s " trailing allowed.
Example "1d2h3m4s\n" allowed trailing whitespace. Good.

Need check empty/blank: `if not isinstance(s,str): raise ValueError`; `if not s.strip(): raise ValueError`. But regex fullmatch on empty would match; check.

Could avoid double regex by using pattern with capturing groups and check any. But findall after validation okay. However if s contains Unicode digits, regex [0-9] rejects. Good.

Potential issue `\s` in Python matches Unicode whitespace. Leading/trailing allowed. Internal only literal spaces. Good.

Need "other separators" invalid. Our internal only literal space. Good.

Need "number without unit" invalid. regex fails.
Need "missing number" invalid.
Need "decimals" invalid.
Need "signs" invalid.
Need "uppercase units" invalid.
Need "unknown unit" invalid.
Need "wrong order" invalid.
Need "repeated unit" invalid.

Let's think if regex allows repeated? fixed groups no.
Could there be a string with no parts but nonempty due to \s*? only whitespace, stripped empty check.
Could there be a string with spaces between digits and unit? fails.
Could there be a string with no space between parts but one part missing? e.g. "1h30m" valid. "1h30" fails.
Could there be "1h 30m" with multiple spaces. valid.
Could there be "1h   30m" valid.
Could there be "1h 30m 4s" valid.
Could there be "1d 4s" valid (skips h,m). Pattern d then h optional absent, m absent, s with spaces. Good.
Could there be "4s 1d" fails.
Could there be "1d 1d" fails.
Could there be "1d 1h 1m 1s 1" fails.
Could there be "1d1h1m1s" valid.
Could there be "1d 1h1m 1s" valid? Pattern d group 1d, h group space 1h, m group 1m no space, s group space 1s. Yes. Is that allowed? Parts may be written together or separated by spaces. Mixed separators? It says parts may be written together or separated by one or more spaces. Mixed likely allowed. Good.
Could there be "1d1h 1m1s" valid.
Could there be "1d 1h 1m1s" valid.

Need final answer code block. No extra. Use `import re`.

Potential concern: The problem asks "Write a function parse_duration(s: str) -> int". They may expect no import? import okay.

Let's craft final:

```python
import re

_DURATION_RE = re.compile(
    r"^\s*(?:(?:[0-9]+d)?(?: *[0-9]+h)?(?: *[0-9]+m)?(?: *[0-9]+s)?)\s*$"
)
_PART_RE = re.compile(r"([0-9]+)([dhms])")
_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}

def parse_duration(s: str) -> int:
    if not isinstance(s, str):
        raise ValueError("duration must be a string")
    if not s.strip():
        raise ValueError("empty duration")
    if _DURATION_RE.fullmatch(s) is None:
        raise ValueError("invalid duration")
    total = 0
    for number, unit in _PART_RE.findall(s):
        total += int(number) * _UNITS[unit]
    return total
```

Need check `_DURATION_RE.fullmatch` with pattern anchored; okay. But `_PART_RE.findall(s)` on string with leading/trailing whitespace and spaces returns parts. Good.

Could there be an issue with regex allowing a string like "1h 30m" but `_PART_RE.findall` returns [('1','h'),('30','m')]. Good.

Need no tests. final code block only.
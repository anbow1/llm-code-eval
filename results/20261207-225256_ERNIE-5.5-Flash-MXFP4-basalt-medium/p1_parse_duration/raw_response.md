```python
import re

_UNIT_SECONDS = {'d': 86400, 'h': 3600, 'm': 60, 's': 1}
_UNIT_ORDER = {'d': 0, 'h': 1, 'm': 2, 's': 3}

# One part: <non-negative integer><unit>, no space between them.
_PART = r'[0-9]+[dhms]'
# Whole (stripped) string: parts joined by zero or more literal spaces only.
# Tabs/newlines/commas/etc. as internal separators will NOT match -> ValueError.
_DURATION_RE = re.compile(rf'{_PART}(?: *{_PART})*')
_PART_RE = re.compile(r'([0-9]+)([dhms])')


def parse_duration(s: str) -> int:
    if not isinstance(s, str):
        raise ValueError("duration must be a string")

    # Leading/trailing whitespace (any kind) is allowed and ignored.
    stripped = s.strip()
    if not stripped:
        raise ValueError("empty or blank duration")

    # Reject anything that isn't a clean sequence of valid parts.
    if _DURATION_RE.fullmatch(stripped) is None:
        raise ValueError(f"invalid duration: {s!r}")

    total = 0
    prev_order = -1
    for num, unit in _PART_RE.findall(stripped):
        order = _UNIT_ORDER[unit]
        # Strictly increasing order enforces correct order AND uniqueness.
        if order <= prev_order:
            raise ValueError(f"units out of order or repeated: {s!r}")
        prev_order = order
        total += int(num) * _UNIT_SECONDS[unit]

    return total
```
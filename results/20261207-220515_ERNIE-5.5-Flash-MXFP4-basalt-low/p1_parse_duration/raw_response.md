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
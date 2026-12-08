```python
import re

_DURATION_RE = re.compile(
    r"(?:([0-9]+)d)?[ ]*(?:([0-9]+)h)?[ ]*(?:([0-9]+)m)?[ ]*(?:([0-9]+)s)?"
)

def parse_duration(s: str) -> int:
    if not isinstance(s, str):
        raise ValueError("duration must be a string")

    s = s.strip()
    if not s:
        raise ValueError("empty duration")

    match = _DURATION_RE.fullmatch(s)
    if match is None:
        raise ValueError("invalid duration")

    days, hours, minutes, seconds = match.groups()
    if days is None and hours is None and minutes is None and seconds is None:
        raise ValueError("invalid duration")

    total = 0
    if days is not None:
        total += int(days) * 86400
    if hours is not None:
        total += int(hours) * 3600
    if minutes is not None:
        total += int(minutes) * 60
    if seconds is not None:
        total += int(seconds)

    return total
```
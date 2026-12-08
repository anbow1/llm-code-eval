```python
import re


def parse_duration(s: str) -> int:
    s = s.strip()
    if not s:
        raise ValueError("empty duration")

    unit_seconds = {
        "d": 86400,
        "h": 3600,
        "m": 60,
        "s": 1,
    }
    unit_order = {
        "d": 0,
        "h": 1,
        "m": 2,
        "s": 3,
    }

    part_pattern = re.compile(r"(\d+)([dhms])")
    total = 0
    last_order = -1
    pos = 0
    length = len(s)

    while pos < length:
        match = part_pattern.match(s, pos)
        if match is None:
            raise ValueError("invalid duration")

        number_text, unit = match.groups()
        order = unit_order[unit]

        if order <= last_order:
            raise ValueError("invalid unit order")

        last_order = order
        total += int(number_text) * unit_seconds[unit]
        pos = match.end()

        if pos < length and s[pos] == " ":
            while pos < length and s[pos] == " ":
                pos += 1

    return total
```
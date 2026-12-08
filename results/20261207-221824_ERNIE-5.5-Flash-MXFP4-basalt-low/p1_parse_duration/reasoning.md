We need answer code block only. Need implement parse_duration per spec. Need be careful parsing. Standard library only, Python 3.11. Need single code block.

Let's reason requirements.

Input str. Convert duration string to total seconds. Rules:
- part <non-negative integer><unit> no space between number and unit. Units d,h,m,s lowercase.
- order d,h,m,s. each at most once. any subset. Parts may together or separated by one or more spaces. Leading/trailing whitespace allowed.
- no normalization "90m" valid.
- Anything else raises ValueError: empty/blank, unknown unit, wrong order, repeated unit, missing number, number without unit, decimals, signs, uppercase, other separators.

Need parse string. Whitespace allowed only spaces? They say separated by one or more spaces. Leading/trailing whitespace allowed. "whitespace" could include tabs? But "other separators" raises. Use ' ' only? Leading/trailing whitespace allowed maybe Python strip removes tabs/newlines; but "other separators" means not allowed. Need interpret. They say one or more spaces. Leading/trailing whitespace allowed. Could accept any whitespace at ends? "whitespace" generic. But internal only spaces. To be strict, strip only spaces? They explicitly "spaces" for separators, "whitespace" leading/trailing. We can use s.strip() which accepts tabs/newlines at ends. But if internal tabs, reject. Fine.

Need parse. Could regex fullmatch with optional spaces between parts. Need ensure no spaces within part. Pattern:
^\s*(?:(\d+)([dhms]))(?:\s+(\d+)([dhms]))*\s*$
But this allows repeated units/order not checked; parse groups. However regex with repeated groups only captures last. Better manual.

Need reject empty after strip. We can scan.

Option regex find parts separated by spaces:
s = s.strip()
if not s: raise
parts = s.split(' ') but multiple spaces produce empties. Could use re.split(r' +', s) after strip. If tabs inside remain in token and fail. Pattern token fullmatch r'(\d+)([dhms])'. But "1h  30m" split works. Leading/trailing stripped. If s contains newline at ends stripped; internal newline remains token fail. Good.

But issue "1h 30m " strip. Good.
If s = "1h\t30m", split(' ') gives ["1h\t30m"], fullmatch fails. Good.
If s = "1h\u00a030m" fail.
If s = "1h 30m" parts.
Need reject number without unit, missing number etc via fullmatch.
Need order. Map unit index. Iterate parts in order. For each match. If unit index <= previous? Since order strictly increasing because each at most once and order. Use last_index = -1; if idx <= last_index raise. Then add.
Potential "1d 1d": idx equal -> reject.
"1h 1d": idx 1 then 0 <=1 reject.
"1d4s": parts one token? Regex token only one part, so "1d4s" would fail if split by spaces. But spec says parts may be written together ("1h30m"). Need parse concatenated parts within token. Need more robust.

Need parse entire string allowing spaces between parts, but no spaces inside part. Concatenated parts e.g. 1h30m. Need tokenize into number+unit sequences, with optional spaces between. Could use regex finditer over entire string and ensure coverage. Pattern r'(\d+)([dhms])' find all. But need ensure separators only spaces between matches and no junk. Approach:
s = s.strip()
if not s: raise
pos=0; last=-1; total=0
while pos < len(s):
  match = re.match(r'(\d+)([dhms])', s[pos:])
  if not match: raise
  num_str, unit = ...
  # But if number has leading zeros? non-negative integer, leading zeros likely allowed? "non-negative integer" lexical digits. "00m" valid? likely yes. int handles.
  idx...
  total...
  pos += match.end()
  # after part, if pos < len:
  # next char must be space or digit (start next part). If space, consume one or more spaces. But if spaces then must be followed by part; loop will match. If end after spaces? We stripped so no trailing spaces. But if multiple spaces and end? stripped removes.
  # If next char is digit, okay concatenated.
  # If next char is unit? e.g. "1hh": after first pos at second h, match fails -> reject.
  # If next char is letter other -> fail.
  # If next char is space: consume all spaces. If pos==len? shouldn't due strip, but if internal trailing? no. Then loop. If after spaces end, loop ends and would accept? But stripped removes trailing spaces, so not. If s originally "1h " strip -> "1h". Good.
  # Need ensure if after spaces next char digit. loop match.
  # But if there are spaces before first? stripped.
  # If there is space between number and unit "1 h": match at pos 0 matches "1"? pattern requires unit immediately, fails because after 1 is space. reject.
  # "1h 30m": after first pos at space, consume spaces, loop match 30m.
  # "1h30m": after first pos at '3', no consume, loop match.
  # "1h 30 m": after 30 pos at space, consume, loop at m fails. reject.
  # "1h  30m": consume all.
  # "1h 30m  " stripped.
  # "1h 30m x": after second pos at space consume, loop at x fail.
  # "1h30m " strip.
  # " 1h" strip.
  # "1h\t30m": after first pos at tab, not space, loop match at tab fails. reject.
  # "\t1h" strip removes tab leading, accepted. Is that okay? leading whitespace allowed. Fine.
  # "1h\n30m": internal newline fail.
  # "1h\u00a030m": fail.
  # "1h 30m\n" strip removes newline trailing accepted. okay.
Need ensure after consuming spaces, if pos==len? Since stripped, no. But if s contains only spaces? stripped empty reject. If internal spaces before end impossible after strip. Good.

Potential issue regex match at pos with pattern r'(\d+)([dhms])' can match prefix of invalid token, e.g. "1h30" -> first 1h, pos at 3, match 30? pattern requires unit after digits, fails. reject. "1h30x" fail. "1h3.0m": after 1h pos at 3, match digits 3 then expects unit but sees ., fail. reject.
"1h+30m": fail.
"1h-30m": fail.
"1h 30m," fail.
"1h30m30s" order check.
"0d" valid total 0.
"00h" valid? likely.
"1d0h" valid? each unit once, order, yes. total.
"1d 0h".
"1d0h0m0s".
"1d0h0m0s ".

Need decide if plus sign etc reject. yes.

Need use re standard. Could avoid regex? Fine.

Need be careful "1h 30m" with split? Our scanner.

Let's craft code:

import re

def parse_duration(s: str) -> int:
    if not isinstance(s, str)? Type says str. Not needed. If not str maybe AttributeError. Could raise ValueError? Not specified. Keep.
    s = s.strip()
    if not s:
        raise ValueError("empty duration")
    unit_seconds = {'d':86400,'h':3600,'m':60,'s':1}
    order = {'d':0,'h':1,'m':2,'s':3}
    total=0
    last=-1
    pos=0
    n=len(s)
    part_re = re.compile(r'(\d+)([dhms])')
    while pos < n:
        m = part_re.match(s, pos)  # compiled pattern.match(string, pos)
        if m is None:
            raise ValueError("invalid duration")
        num_text, unit = m.groups()
        idx=order[unit]
        if idx <= last:
            raise ValueError("invalid unit order")
        last=idx
        total += int(num_text)*unit_seconds[unit]
        pos = m.end()
        if pos < n and s[pos] == ' ':
            # consume spaces
            while pos < n and s[pos] == ' ':
                pos += 1
            # after spaces, must be another part; loop handles. But if pos==n? stripped prevents, but if not? Could raise? If s had trailing spaces stripped. no.
    return total

Need consider s.strip() removes all whitespace including internal? no. If s = "1h \t30m": after first pos at space, consume space, pos at tab, loop match fails. good.
If s = "1h\t 30m": after first pos tab not space, loop match fails.
If s = "1h 30m" good.
If s = "1h   " strip -> "1h".
If s = "1h \t" strip -> "1h" because trailing whitespace includes tab after space, accepted. Leading/trailing whitespace allowed. okay.
If s = "1h \t 30m" internal tab fail.
Potential issue with strip removing leading/trailing non-space whitespace, accepted. Fine.

But wait: "Parts may be ... separated by one or more spaces" and "Leading/trailing whitespace allowed." If string is "1h\u00a030m" internal non-breaking space not ' ', fail. Good.

Need ensure "1h 30m" with multiple spaces. yes.

Potential issue "1h 30m 40s" works.
Potential issue "1h30m 40s" works.
Potential issue "1h 30m40s" works.
Potential issue "1h30m40s" works.

Need no tests, no example, no input, no printing. Single code block. Good.

But let's think if any hidden edge cases. The problem likely from coding challenge. Need robust.

Could use re.fullmatch with pattern and parse groups? Manual is fine.

Need only standard library. import re.

Potential concern: `part_re.match(s, pos)` with compiled pattern and pos. In Python, `Pattern.match(string, pos)` works. Good.

Potential concern: `int(num_text)` can handle huge numbers; Python 3.11 has max digits limit (4300) raising ValueError for huge integer strings. That would be ValueError, acceptable? Anything else raises ValueError. If huge number > limit, int raises ValueError, okay. But if number has 5000 digits, ValueError. Fine. If number has leading zeros huge maybe ValueError. Accept.

Potential concern: "non-negative integer" with leading zeros. int handles. Good.

Potential concern: "0" no unit -> match fails. ValueError.
"  " -> empty after strip. ValueError.
"" -> ValueError.
"1H" -> match fails. ValueError.
"1h30M" -> after 1h pos at 3, match 30? pattern unit [dhms] fails at M. ValueError.
"1h 30M" fail.
"1d2h3m4s5" after 4s pos at 5, match digits 5 no unit fail.
"1d2h3m4s " strip.
"1d2h3m4s  " strip.
"1d2h3m4s\t" strip removes tab trailing accepted. Leading/trailing whitespace allowed. okay.
"1d2h3m4s\n" accepted.
"1d2h3m4s\r\n" accepted.
"1d2h3m4s\v" accepted. Is vertical tab whitespace? Python strip yes. Leading/trailing whitespace allowed. okay.
"1d2h3m4s\f" accepted.
"1d2h3m4s\u2003" accepted trailing. okay.

Could there be issue with `s.strip()` removing leading/trailing whitespace that includes spaces between parts? no.

Need final code block only. No explanation. Ensure code complete. Use type hints.

Let's produce.
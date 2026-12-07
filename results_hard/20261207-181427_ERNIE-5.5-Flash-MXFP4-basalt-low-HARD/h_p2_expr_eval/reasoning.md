We need to write a recursive descent parser / tokenizer producing Fraction values.

Key rules:
- Numbers: integers or decimals "12", "3.5", ".5", "7.". Convert via Fraction(str). Note Fraction("7.") — does that work? Fraction("7.") in Python 3.11... Let me think. Fraction accepts strings like "7." I believe yes: the regex allows `\d*\.?\d*` with digits... Actually the Fraction regex is:

```
\A\s*(?P<sign>[-+]?)(?=\d|\.\d)(?P<num>\d*)?
(?:/(?P<denom>\d*))?
|
(?P<decimal>\d*)?
(?:\.(?P<decimal2>\d*))?
(?:E(?P<exp>[-+]?\d+))?
\s*\Z
```

Hmm, in 3.11 the regex is:

```python
_RATIONAL_FORMAT = re.compile(r"""
    \A\s*                      # optional whitespace at the start, then
    (?P<sign>[-+]?)            # an optional sign, then
    (?=\d|\.\d)                # lookahead for digit or .digit
    (?P<num>\d*)               # numerator (possibly empty)
    (?:                        # followed by
       (?:/(?P<denom>\d+))?    # an optional denominator
    |                          # or
       (?:\.(?P<decimal>\d*))? # an optional fractional part
       (?:E(?P<exp>[-+]?\d+))? # and optional exponent
    )
    \s*\Z                      # and optional whitespace to finish
""", re.VERBOSE | re.IGNORECASE)
```

For "7.": lookahead `(?=\d|\.\d)` — "7" is digit, ok. num = "7", then `(?:\.(?P<decimal>\d*))?` matches "." with decimal = "". Then value computed: num digits + decimal digits → 7, scale 10^0 = 1. So Fraction("7.") == 7. Good.

For ".5": lookahead `\.\d` matches. num = "" , then `\.(?P<decimal>\d*)` matches ".5". Good.

But careful: Fraction also accepts "1e5" and "1/2" — we must not allow those since our tokenizer only accepts digits and dot. Our tokenizer will reject "/" inside number and "e". Good. Also we should reject "1..2" — tokenizer: number regex `\d*\.\d*|\d+` — for "1..2", matches "1." then next char "." starts a new number ".2"? That would give tokens NUM(1.), NUM(.2) → trailing tokens → ValueError. Good.

Careful: number regex must require at least one digit: `(?:\d+\.\d*|\.\d+|\d+)`. For "1." → `\d+\.\d*` matches "1.". For ".5" → `\.\d+`. For "12" → `\d+`. Good. And "." alone → no match → unknown character → ValueError.

Tokenizer: identifiers `[A-Za-z_][A-Za-z0-9_]*`. Then if next char is "(" it's a function call; else variable. Note "abs 3" → identifier abs not followed by "(" → treated as variable → unknown name → NameError? But spec says "abs 3" is a syntax error → ValueError. Hmm. Spec lists "abs 3" under syntax errors → ValueError. So a name not followed by "(" that is a known function name should be ValueError. Simplest: in primary, if identifier is a function name (abs/min/max) and not followed by "(" → ValueError. If followed by "(", parse function. Otherwise variable lookup → NameError if unknown.

Actually careful: what if variables contains "abs"? Spec doesn't say; treat function names as reserved-ish. I'll raise ValueError for bare function name.

Grammar precedence (lowest to highest):
expr := term (('+'|'-') term)*
term := unary? Actually: term := factor (('*'|'/') factor)*
factor := ('+'|'-') factor | power   — unary minus binds looser than ^: -2^2 = -(2^2) = -4.
power := primary ('^' factor)?  — right-associative, and allows unary sign right after ^: 2^-1. So power := primary ['^' unary] where unary handles signs and recursion. Right-assoc: 2^3^2 → primary 2, '^', then unary → factor → power → primary 3, '^', unary → 2 → 3^2=9 → 2^9. Good.

But careful: -2^2: factor sees '-', then factor → power → 2^2 = 4, negate → -4. Good.

2^-1: power: primary 2, '^', then unary → '-' factor → power → 1 → -1. exponent -1 integer. 2^-1 = Fraction(1,2). Good.

What about 2^3^2 with unary: fine.

Exponent must be integer: check exponent.denominator == 1. 0 ^ negative → ZeroDivisionError. Fraction(0) ** -1 raises ZeroDivisionError already: Fraction(0)**-1 → ZeroDivisionError("Fraction(0, 1)"). Actually let me just check explicitly.

Also negative base with integer exponent fine.

Note: exponent must be integer — but also huge exponents could be DoS; not required to handle.

Division by zero: Fraction division by zero raises ZeroDivisionError. Good.

Functions: abs exactly 1 arg; min/max 1+ args. Wrong number → ValueError. Unknown function → ValueError.

0^0 = 1 in Fraction. Fine.

Also need: "1)" trailing tokens → ValueError. Empty input → ValueError.

Let me write the tokenizer producing list of tuples.

Implementation:

```python
import re
from fractions import Fraction

_TOKEN_RE = re.compile(r"""
    (?P<ws>\s+)
  | (?P<num>(?:\d+\.\d*|\.\d+|\d+))
  | (?P<name>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<op>[+\-*/^(),])
""", re.VERBOSE)
```

Note: inside character class, `\-` fine, `^` not first so literal.

Tokenize loop with pos; if no match → ValueError.

Parser class with tokens list and index.

Let me write code.

```python
def evaluate(expr: str, variables: dict | None = None) -> Fraction:
    if not isinstance(expr, str):
        raise ValueError(...)
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")
    parser = _Parser(tokens, variables if variables is not None else {})
    value = parser.parse_expression()
    if parser.peek() is not None:
        raise ValueError("trailing tokens")
    return value
```

Ensure value is Fraction: variables values int or Fraction → convert with Fraction(v). Result of operations on Fraction and int is Fraction. abs(Fraction) → Fraction. min/max return one of args, which are Fractions. Good. But to be safe, wrap final in Fraction(value).

Parser:

```python
class _Parser:
    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def next(self):
        tok = self.peek()
        if tok is None: raise ValueError("unexpected end")
        self.pos += 1
        return tok

    def accept_op(self, op):
        tok = self.peek()
        if tok is not None and tok[0] == 'op' and tok[1] == op:
            self.pos += 1
            return True
        return False

    def expect_op(self, op):
        if not self.accept_op(op): raise ValueError(...)
```

parse_expression: additive.
parse_term: multiplicative.
parse_unary: if op '+'/'-' consume and recurse; else parse_power.
parse_power: base = parse_primary(); if accept '^': exponent = parse_unary(); compute.

Wait: right-assoc with unary after ^: parse_unary → parse_power → ... yes.

But careful: 2^3*4: term → unary → power: 2 ^ (unary→power→3) then power returns; term sees '*' → 4. Good, ^ binds tighter than *.

compute power:

```python
def _power(base, exp):
    if exp.denominator != 1:
        raise ValueError("exponent must be an integer")
    n = exp.numerator
    if base == 0 and n < 0:
        raise ZeroDivisionError("0 cannot be raised to a negative power")
    return base ** n
```

Fraction ** int works with negative int giving Fraction. Good.

primary: number → Fraction(text); name → function or variable; '(' expr ')'.

Function parsing:

```python
name_tok = self.next()  # kind 'name'
if self.accept_op('('):
    args = []
    if not self.accept_op(')'):
        while True:
            args.append(self.parse_expression())
            if self.accept_op(','): continue
            self.expect_op(')')
            break
    ...
```

Wait: `min()` → 0 args → ValueError for min/max; abs with 0 args → ValueError. Good.

Trailing comma "min(1,)" → after ',' loop parse_expression → primary sees ')' → ValueError. Good.

Now for name not followed by '(': if name in _FUNCS → ValueError; else variable lookup: if name not in variables → NameError(name). Return Fraction(variables[name]).

Note: unknown name -> NameError. But name that's a function name used bare → ValueError per "abs 3" rule.

Edge: "2 3" → after parse, trailing token → ValueError. Good.

Edge: "1..2" handled.

Edge: unknown character e.g. "1 $ 2" → tokenizer ValueError.

Also need to handle non-str? Not needed.

Also recursion depth for "--3" fine.

One more: unary sign allowed right after ^, but what about "2^+1"? parse_unary handles '+' → 1. Fine.

What about "-2^-2"? factor '-' → factor → power 2 ^ (unary -2) = 1/4 → -1/4. Fine.

Now potential subtlety: "2^3^2" right assoc = 512. Our parse: power: primary 2, accept ^, parse_unary → parse_power: primary 3, accept ^, parse_unary → parse_power → primary 2 → returns 2; 3**2=9; then 2**9=512. ✓

Also "0 ^ negative" e.g. "0^-1" → ZeroDivisionError. ✓

Division by zero: Fraction(1)/Fraction(0) raises ZeroDivisionError. ✓

Write final code with docstrings minimal. No printing, no tests.

Token representation: tuples (kind, value). Kinds: 'num','name','op'.

Let me write the final code.

Also validate variables values? Convert with Fraction(v) — if invalid raises TypeError; not specified. Fine.

Final code.
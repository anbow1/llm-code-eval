```python
"""Exact arithmetic evaluator built on fractions.Fraction (standard library only)."""

from __future__ import annotations

import re
from fractions import Fraction

__all__ = ["evaluate"]

_TOKEN_RE = re.compile(
    r"""
      (?P<ws>\s+)
    | (?P<num>(?:\d+\.\d*|\.\d+|\d+))
    | (?P<name>[A-Za-z_][A-Za-z0-9_]*)
    | (?P<op>[+\-*/^(),])
    """,
    re.VERBOSE,
)

_FUNCTIONS = ("abs", "min", "max")


def _tokenize(expr: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    pos = 0
    length = len(expr)
    while pos < length:
        match = _TOKEN_RE.match(expr, pos)
        if match is None:
            raise ValueError(f"invalid character at position {pos}: {expr[pos]!r}")
        pos = match.end()
        kind = match.lastgroup
        if kind == "ws":
            continue
        tokens.append((kind, match.group()))
    return tokens


def _power(base: Fraction, exponent: Fraction) -> Fraction:
    if exponent.denominator != 1:
        raise ValueError("exponent must evaluate to an integer")
    n = exponent.numerator
    if base == 0 and n < 0:
        raise ZeroDivisionError("0 cannot be raised to a negative power")
    return base ** n


class _Parser:
    def __init__(self, tokens: list[tuple[str, str]], variables: dict) -> None:
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    # --- token helpers -------------------------------------------------
    def peek(self) -> tuple[str, str] | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def advance(self) -> tuple[str, str]:
        token = self.peek()
        if token is None:
            raise ValueError("unexpected end of expression")
        self.pos += 1
        return token

    def accept_op(self, op: str) -> bool:
        token = self.peek()
        if token is not None and token[0] == "op" and token[1] == op:
            self.pos += 1
            return True
        return False

    def expect_op(self, op: str) -> None:
        if not self.accept_op(op):
            raise ValueError(f"expected {op!r}")

    # --- grammar -------------------------------------------------------
    def parse_expression(self) -> Fraction:
        value = self.parse_term()
        while True:
            if self.accept_op("+"):
                value = value + self.parse_term()
            elif self.accept_op("-"):
                value = value - self.parse_term()
            else:
                return value

    def parse_term(self) -> Fraction:
        value = self.parse_unary()
        while True:
            if self.accept_op("*"):
                value = value * self.parse_unary()
            elif self.accept_op("/"):
                divisor = self.parse_unary()
                if divisor == 0:
                    raise ZeroDivisionError("division by zero")
                value = value / divisor
            else:
                return value

    def parse_unary(self) -> Fraction:
        if self.accept_op("+"):
            return self.parse_unary()
        if self.accept_op("-"):
            return -self.parse_unary()
        return self.parse_power()

    def parse_power(self) -> Fraction:
        base = self.parse_primary()
        if self.accept_op("^"):
            return _power(base, self.parse_unary())
        return base

    def parse_primary(self) -> Fraction:
        token = self.advance()
        kind, text = token
        if kind == "num":
            return Fraction(text)
        if kind == "name":
            return self.parse_name(text)
        if text == "(":
            value = self.parse_expression()
            self.expect_op(")")
            return value
        raise ValueError(f"unexpected token {text!r}")

    def parse_name(self, name: str) -> Fraction:
        if self.accept_op("("):
            args = self.parse_arguments()
            if name == "abs":
                if len(args) != 1:
                    raise ValueError("abs() expects exactly 1 argument")
                return abs(args[0])
            if name == "min":
                if not args:
                    raise ValueError("min() expects at least 1 argument")
                return min(args)
            if name == "max":
                if not args:
                    raise ValueError("max() expects at least 1 argument")
                return max(args)
            raise ValueError(f"unknown function: {name!r}")
        if name in _FUNCTIONS:
            raise ValueError(f"function {name!r} requires parentheses")
        if name not in self.variables:
            raise NameError(name)
        return Fraction(self.variables[name])

    def parse_arguments(self) -> list[Fraction]:
        args: list[Fraction] = []
        if self.accept_op(")"):
            return args
        while True:
            args.append(self.parse_expression())
            if self.accept_op(","):
                continue
            self.expect_op(")")
            return args


def evaluate(expr: str, variables: dict | None = None) -> Fraction:
    """Evaluate an arithmetic expression exactly, returning a Fraction."""
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")
    parser = _Parser(tokens, {} if variables is None else variables)
    result = parser.parse_expression()
    if parser.peek() is not None:
        raise ValueError(f"unexpected trailing token {parser.peek()[1]!r}")
    return Fraction(result)
```
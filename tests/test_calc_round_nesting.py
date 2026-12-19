"""Regression tests for precision and parser limits."""
import subprocess
import sys
from pathlib import Path

import pytest

from localmind.skills import calc


def test_extreme_negative_round_is_bounded():
    proc = subprocess.run(
        [sys.executable, "-c",
         "from localmind.skills import calc; print(calc.run('calc round(1, -10**8)', None))"],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True, text=True, timeout=5, check=True,
    )
    assert "too large" in proc.stdout


@pytest.mark.parametrize("value", ["1", "1.25"])
@pytest.mark.parametrize("sign", [-1, 1])
def test_precision_boundary(value, sign):
    limit = calc._MAX_ROUND_DIGITS
    assert (10 ** limit).bit_length() <= calc._MAX_INT_BITS
    assert (10 ** (limit + 1)).bit_length() > calc._MAX_INT_BITS
    n = sign * limit
    assert calc.safe_eval(f"round({value}, {n})") == round(calc.safe_eval(value), n)
    with pytest.raises(calc._TooLarge):
        calc.safe_eval(f"round({value}, {n + sign})")


def test_normal_round():
    assert calc.safe_eval("round(3.14159, 2)") == 3.14
    assert calc.safe_eval("round(1234, -2)") == 1200
    assert calc.safe_eval("round(2.5)") == 2
    with pytest.raises(TypeError):
        calc.safe_eval("round(1, 1.5)")


def test_nested_input_is_not_echoed():
    expr = "(" * 4999 + "1" + ")" * 4999
    with pytest.raises(calc._TooLong):
        calc.safe_eval(expr)
    reply = calc.run("calc " + expr, None)
    assert "too long" in reply and len(reply) < 150


def test_normal_syntax_error():
    with pytest.raises(SyntaxError):
        calc.safe_eval("2 +")
    assert calc.run("calc 2 +", None).startswith("Could not evaluate '2 +': ")

"""Long expressions are abbreviated in replies; huge literals do not escape."""
import pytest

from localmind.skills import calc

LIMIT = 200


@pytest.mark.parametrize(
    "expr",
    [
        "1+" * 4999,  # syntax error
        "1/0+" * 500 + "1",  # division by zero
        "10.0**400+" + "1+" * 500 + "1",  # float overflow
        "sqrt(-1)+" + "1+" * 500 + "1",  # ValueError
        "max(1)+" + "1+" * 500 + "1",  # TypeError
        "1+" * 500 + "1",  # successful result
    ],
    ids=["syntax", "zerodiv", "overflow", "value", "type", "success"],
)
def test_long_expression_is_abbreviated(expr):
    reply = calc.run("calc " + expr, None)
    assert expr not in reply
    assert f"{expr[:LIMIT]}... [truncated, {len(expr)} characters]" in reply
    assert len(reply) < 400


def test_long_function_name_is_abbreviated():
    name = "f" * 9000
    reply = calc.run(f"calc {name}(1)", None)
    assert reply == (
        "I can only do safe arithmetic: function "
        f"'{name[:LIMIT]}... [truncated, 9000 characters]' is not allowed."
    )


@pytest.mark.parametrize("length", [LIMIT, LIMIT + 1])
def test_abbreviation_boundary(length):
    expr = "1" + " " * (length - 3) + "/0"
    assert len(expr) == length
    reply = calc.run("calc " + expr, None)
    assert (f"'{expr}'" in reply) is (length == LIMIT)
    assert ("truncated" in reply) is (length > LIMIT)


@pytest.mark.parametrize("digits", [2501, 4000, 9990])
@pytest.mark.parametrize("sign", ["", "-", "+"])
def test_huge_hex_literal_returns_message(sign, digits):
    reply = calc.run(f"calc {sign}0x{'f' * digits}", None)
    assert reply == (
        "That number is too large to calculate: "
        "result has more than 10000 bits."
    )


def test_huge_literal_with_small_result_still_works():
    expr = f"0x{'f' * 3000} % 7"
    assert calc.safe_eval(expr) == int("f" * 3000, 16) % 7


def test_long_parser_message_is_abbreviated():
    # Python 3.12+ quotes the whole f-string conversion name in its message.
    reply = calc.run('calc f"{1!' + "z" * 9000 + '}"', None)
    assert reply.startswith("Could not evaluate ")
    assert len(reply) < 600

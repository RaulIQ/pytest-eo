import ast

from hamcrest import assert_that, empty

from pytest_eo.nothing import Nothing


def test_ignores_none_used_only_in_a_comparison() -> None:
    assert_that(
        tuple(
            Nothing("ENC401").visit(ast.parse("x is None", mode="eval").body)
        ),
        empty(),
        "a comparison with None isnt left alone",
    )

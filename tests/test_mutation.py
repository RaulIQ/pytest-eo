import ast

from hamcrest import assert_that, empty

from pytest_eo.mutation import Mutation


def test_ignores_a_write_to_a_different_object() -> None:
    assert_that(
        Mutation("self").visit(ast.parse("other._value = self._value").body[0]),
        empty(),
        "a write to a different object isnt ignored",
    )

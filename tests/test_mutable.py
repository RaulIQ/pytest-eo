import ast

import pytest
from hamcrest import assert_that, is_

from pytest_eo.mutable import Mutable


@pytest.mark.parametrize(
    "value",
    ["tuple([1, 2])", "frozenset()", "(7, (9,))", "'list'", "items.copy()"],
)
def test_ignores_values_without_a_known_mutable_container(value: str) -> None:
    assert_that(
        Mutable(("letters",)).visit(ast.parse(value, mode="eval").body),
        is_(False),
        "a value without a known mutable container doesnt pass",
    )

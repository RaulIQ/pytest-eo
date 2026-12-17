import ast

import pytest
from hamcrest import assert_that, equal_to

from pytest_eo.effects import Effects


@pytest.mark.parametrize(
    "body",
    [
        "return self._items.pop()",
        "self._items.append(7)\nreturn 9",
        "self._value += 1\nreturn self._value",
        "self._value = 7\nreturn self",
        "del self._items[0]\nreturn 5",
        "self._items[3] = 8\nreturn 9",
    ],
)
def test_detects_queries_that_change_the_object(body: str) -> None:
    assert_that(
        set(Effects("self").visit(ast.parse(body))),
        equal_to({"change", "data"}),
        "a change made by a query isnt detected",
    )


@pytest.mark.parametrize(
    "body",
    [
        "return self._value + 1",
        "items = list(self._items)\nreturn items.pop()",
        "return self._items.copy().pop()",
        "def tick(): self._items.clear()\nreturn 9",
        "return lambda: self._items.pop()",
        "return Pile(self._items + (1,))",
    ],
)
def test_ignores_changes_outside_the_query(body: str) -> None:
    assert_that(
        set(Effects("self").visit(ast.parse(body))),
        equal_to({"data"}),
        "a query without direct state changes doesnt pass",
    )

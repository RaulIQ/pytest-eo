import ast

import pytest
from hamcrest import assert_that, equal_to

from pytest_eo.state import State


@pytest.mark.parametrize(
    "field",
    [
        "_letters: list[int]",
        "_letters: dict",
        "_letters: set[str]",
        "_letters: collections.deque[int]",
        "_letters: tuple[tuple[int, typing.List[int]], ...]",
        "_letters: 'tuple[str, deque]'",
        "_letters = (5, [])",
        "_letters = field(default_factory=dict)",
        "def __init__(self): self._letters = set()",
        "def __init__(self): self._letters: list[str] = []",
        "def __init__(self, data: list[int]): self._letters = data",
    ],
)
def test_rejects_a_mutable_field_once(field: str) -> None:
    assert_that(
        tuple(
            text.split()[0]
            for _, _, text in State("class", ()).visit(ast.parse(field).body[0])
        ),
        equal_to(("ENC300",)),
        "a mutable field isnt reported exactly once",
    )


@pytest.mark.parametrize(
    "field",
    [
        "_letters: tuple[int, ...]",
        "_letters: ClassVar[list[str]]",
        "_letters: Literal['list']",
        "_letters: Callable[[], list[int]]",
        "_letters: type[dict]",
        "def __init__(self, names: list[str]): self._letters = tuple(names)",
    ],
)
def test_allows_a_field_that_doesnt_hold_a_mutable_value(field: str) -> None:
    assert_that(
        tuple(State("class", ()).visit(ast.parse(field).body[0])),
        equal_to(()),
        "a field without mutable values doesnt pass",
    )

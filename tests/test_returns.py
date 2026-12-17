import ast

import pytest
from hamcrest import assert_that, empty, equal_to

from pytest_eo.annotation import Annotation
from pytest_eo.returns import Returns


def problems(code: str) -> tuple[str, ...]:
    return tuple(
        text.split()[0]
        for node in ast.walk(ast.parse(code))
        for _, _, text in Returns(Annotation(("Optional", "None"))).visit(node)
    )


@pytest.mark.parametrize(
    "code",
    [
        "def f() -> None: return",
        "async def f() -> 'None': pass",
        "def f() -> Callable[[], None]: return task",
        "def f() -> Generator[int, None, None]: yield 7",
        "def f() -> str: return 'None'",
        "def f() -> Literal['None']: return 'None'",
    ],
)
def test_allows_commands_and_nonnullable_results(code: str) -> None:
    assert_that(
        problems(code),
        empty(),
        "a command or nonnullable result doesnt pass",
    )


@pytest.mark.parametrize(
    "code",
    [
        "def f() -> int | None: return 7",
        "def f() -> 'typing.Optional[str]': return 'x'",
        "async def f() -> typing.Union[int, None]: return 5",
        "def f() -> None: return None",
        "def f(): return None if flag else 1",
        "lambda: None",
    ],
)
def test_rejects_a_nullable_result(code: str) -> None:
    assert_that(
        problems(code),
        equal_to(("ENC401",)),
        "a nullable result isnt reported",
    )

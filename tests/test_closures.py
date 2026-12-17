import ast
import symtable

import pytest
from hamcrest import assert_that, empty, equal_to

from pytest_eo.closures import Closures


def problems(code: str) -> tuple[tuple[int, int, str], ...]:
    return tuple(
        Closures(
            symtable.symtable(code, "reed.py", "exec"), ast.parse(code)
        ).problems(),
    )


@pytest.mark.parametrize(
    "body",
    [
        "return lambda x: x",
        "return lambda: outside",
        "return lambda y=x: y",
        "return tuple(x + y for y in range(3))",
        "def local():\n        x = 7\n        return x",
    ],
)
def test_ignores_names_that_arent_captured(body: str) -> None:
    assert_that(
        problems(f"outside = 3\ndef main(x):\n    {body}"),
        empty(),
        "a function without captures doesnt pass",
    )


def test_reports_captures_of_arguments_and_local_names() -> None:
    assert_that(
        tuple(
            (line, column)
            for line, column, _ in problems(
                "def main(x):\n"
                "    y = 17\n"
                "    async def read(): return x + y\n"
                "    return lambda x: x, lambda: y\n",
            )
        ),
        equal_to(((3, 4), (4, 24))),
        "a closure isnt reported exactly once at its definition",
    )

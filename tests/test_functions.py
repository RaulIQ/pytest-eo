import ast

import pytest
from hamcrest import assert_that, empty, equal_to

from pytest_eo.functions import Functions


@pytest.mark.parametrize(
    "code",
    [
        "async def main(): pass",
        "def pytest_addoption(parser): pass",
        "@pytest.fixture(scope='session')\ndef box(): pass",
        "@fixture\nasync def box(): pass",
        "class Box:\n    async def open(self): pass",
        "def main():\n    class Box:\n        def open(self): pass",
    ],
)
def test_allows_entry_points_fixtures_and_methods(code: str) -> None:
    assert_that(
        tuple(Functions("module").visit(ast.parse(code))),
        empty(),
        "a fixture, entry point or method doesnt pass",
    )


def test_finds_coroutines_and_nested_functions_inside_branches() -> None:
    assert_that(
        tuple(
            (line, column, text.split()[0])
            for line, column, text in Functions("module").visit(
                ast.parse(
                    "if ready:\n    async def fetch():\n"
                    "        if warm:\n            def main(): pass",
                ),
            )
        ),
        equal_to(((2, 4, "ENC200"), (4, 12, "ENC201"))),
        "definitions inside branches arent reported in their own scopes",
    )

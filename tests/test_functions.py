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
    tree = ast.parse(code)
    assert_that(
        tuple(Functions("module", tree).visit(tree)),
        empty(),
        "a fixture, entry point or method doesnt pass",
    )


def test_finds_coroutines_and_nested_functions_inside_branches() -> None:
    tree = ast.parse(
        "if ready:\n    async def fetch():\n"
        "        if warm:\n            def main(): pass",
    )
    assert_that(
        tuple(
            (line, column, text.split()[0])
            for line, column, text in Functions("module", tree).visit(tree)
        ),
        equal_to(((2, 4, "ENC200"), (4, 12, "ENC201"))),
        "definitions inside branches arent reported in their own scopes",
    )


def test_reports_read_only_globals_even_with_a_nested_assignment() -> None:
    tree = ast.parse(
        "def main():\n    global total\n"
        "    def tick(): total = 17\n    return total",
    )
    assert_that(
        tuple(
            line
            for line, _, text in Functions("module", tree).visit(tree)
            if text.startswith("ENC203")
        ),
        equal_to((2,)),
        "a read-only global isnt reported in its own scope",
    )

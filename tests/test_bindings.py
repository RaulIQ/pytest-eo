import ast

from hamcrest import assert_that, equal_to

from pytest_eo.bindings import Bindings


def test_collects_only_updates_covered_by_global_statement() -> None:
    assert_that(
        tuple(
            Bindings(("a", "b", "c", "d", "e", "f", "g")).visit(
                ast.parse(
                    "a = 3\nif ready: b += 1\ndel c\nimport box as d\n"
                    "def e(): f = 4\nfor g in items: pass",
                ),
            ),
        ),
        equal_to(("a", "b", "c", "d", "e")),
        "bindings in the current scope arent separated from nested ones",
    )

import ast

from hamcrest import assert_that, equal_to

from pytest_eo.declarations import Declarations


def test_reports_a_global_when_only_one_name_is_assigned() -> None:
    tree = ast.parse("global rose, thorn\nrose = 17")
    assert_that(
        tuple(Declarations(tree).visit(tree.body[0])),
        equal_to(((1, 0, "ENC203 global declaration"),)),
        "a mixed global declaration isnt reported",
    )

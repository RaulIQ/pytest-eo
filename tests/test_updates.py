import ast

from hamcrest import assert_that, empty

from pytest_eo.updates import Updates


def test_doesnt_count_item_assignment_as_rebinding() -> None:
    assert_that(
        tuple(Updates(("rope",)).visit(ast.parse("rope[0] = 9").body[0])),
        empty(),
        "item assignment isnt separate from rebinding",
    )

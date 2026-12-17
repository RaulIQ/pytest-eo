import ast

from hamcrest import assert_that, is_

from pytest_eo.annotation import Annotation


def test_reads_a_quoted_container_in_a_union() -> None:
    assert_that(
        Annotation(("deque",)).visit(
            ast.parse(
                "int | 'tuple[collections.deque[str]]'", mode="eval"
            ).body,
        ),
        is_(True),
        "a quoted container isnt recognized in a union",
    )

import ast

import pytest
from hamcrest import assert_that, equal_to

from pytest_eo.annotation import Annotation
from pytest_eo.arguments import Arguments


@pytest.mark.parametrize(
    "code",
    [
        "f(None)",
        "f(name=None)",
        "def f(x=None, /): pass",
        "def f(*, x=None): pass",
        "def f(x: None): pass",
        "def f(x: Literal[1, None]): pass",
        "def f(*x: 'int | None'): pass",
        "def f(**x: typing.Optional[int]): pass",
        "async def f(x: Union[None, int]): pass",
        "lambda x=None: x",
        "send(3 if ready else None)",
    ],
)
def test_rejects_a_nullable_argument(code: str) -> None:
    assert_that(
        tuple(
            text.split()[0]
            for node in ast.walk(ast.parse(code))
            for _, _, text in Arguments(Annotation(("Optional", "None"))).visit(
                node
            )
        ),
        equal_to(("ENC400",)),
        "a nullable argument isnt reported once",
    )

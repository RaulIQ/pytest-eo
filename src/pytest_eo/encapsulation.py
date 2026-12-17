"""Encapsulation, which flake8 runs over every file of the project."""

import ast
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from itertools import chain
from pathlib import PurePath
from typing import final

from typing_extensions import override

from pytest_eo.annotation import Annotation
from pytest_eo.arguments import Arguments
from pytest_eo.capacity import Capacity
from pytest_eo.closures import Closures
from pytest_eo.extension import Extension
from pytest_eo.functions import Functions
from pytest_eo.returns import Returns
from pytest_eo.scopes import Scopes


@final
@dataclass(frozen=True, slots=True)
class Encapsulation(Extension):
    """Classes that encapsulate as little as possible, but something.

    Elegant Objects asks for one to four attributes per class: fewer is a
    bag of procedures, more is a class that does too much.
    """

    tree: ast.Module  # noqa: PEO301 - flake8 passes it by this very name
    filename: str  # noqa: PEO301 - flake8 passes it by this very name
    lines: Sequence[str]  # noqa: PEO301 - flake8 supplies the source by name

    @override
    def run(self) -> Iterator[tuple[int, int, str, type[object]]]:
        """Check class size everywhere and object design in production."""
        for node in ast.walk(self.tree):
            for line, column, text in Capacity().visit(node):
                yield line, column, text, Encapsulation
        path = PurePath(self.filename)
        if "tests" in path.parts or any(
            path.match(pattern)
            for pattern in ("test_*.py", "*_test.py", "conftest.py")
        ):
            return
        nullable = Annotation(("None", "NoneType", "Optional"))
        for line, column, text in chain(
            Functions("module", self.tree).visit(self.tree),
            (
                problem
                for rule in (Arguments(nullable), Returns(nullable))
                for node in ast.walk(self.tree)
                for problem in rule.visit(node)
            ),
            Closures(
                Scopes("".join(self.lines), self.filename),
                self.tree,
            ).problems(),
        ):
            yield line, column, text, Encapsulation

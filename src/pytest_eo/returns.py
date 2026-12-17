"""ENC401: queries return data and commands return nothing."""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from typing import final

from typing_extensions import override

from pytest_eo.annotation import Annotation
from pytest_eo.nothing import Nothing

_Problems = Iterator[tuple[int, int, str]]
_RESULT = Nothing("ENC401 result must not be None")


@final
@dataclass(frozen=True, slots=True)
class Returns(ast.NodeVisitor):
    """Nullable return annotations and explicit None results."""

    _nullable: Annotation

    @override
    def generic_visit(self, node: ast.AST) -> _Problems:
        """Ignore statements without a result."""
        return iter(())

    @override
    def visit_FunctionDef(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> _Problems:
        """Allow the return annotation of a command."""
        hint = node.returns
        if (
            hint
            and ast.unparse(hint) not in {"None", "'None'"}
            and self._nullable.visit(hint)
        ):
            yield (
                hint.lineno,
                hint.col_offset,
                "ENC401 return type must not allow None",
            )

    @override
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> _Problems:
        """Check a coroutine's declared result."""
        return self.visit_FunctionDef(node)

    @override
    def visit_Return(self, node: ast.Return) -> _Problems:
        """Allow a bare return from a command."""
        if node.value:
            yield from _RESULT.visit(node.value)

    @override
    def visit_Lambda(self, node: ast.Lambda) -> _Problems:
        """Check the result of an anonymous function."""
        yield from _RESULT.visit(node.body)

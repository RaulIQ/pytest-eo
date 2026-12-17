"""Explicit None values in an argument or result."""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from typing import final

from typing_extensions import override

_Problems = Iterator[tuple[int, int, str]]


@final
@dataclass(frozen=True, slots=True)
class Nothing(ast.NodeVisitor):
    """Literal None, including branches of a conditional expression."""

    _message: str

    @override
    def generic_visit(self, node: ast.AST) -> _Problems:
        """Leave the result of any other expression to manual review."""
        return iter(())

    @override
    def visit_Constant(self, node: ast.Constant) -> _Problems:
        """Report the literal at its own position."""
        if node.value is None:
            yield node.lineno, node.col_offset, self._message

    @override
    def visit_IfExp(self, node: ast.IfExp) -> _Problems:
        """Check both possible results without inspecting the condition."""
        yield from self.visit(node.body)
        yield from self.visit(node.orelse)

"""ENC400: arguments must have a value."""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from typing import final

from typing_extensions import override

from pytest_eo.annotation import Annotation
from pytest_eo.nothing import Nothing

_Problems = Iterator[tuple[int, int, str]]
_ARGUMENT = Nothing("ENC400 argument must not be None")


@final
@dataclass(frozen=True, slots=True)
class Arguments(ast.NodeVisitor):
    """Arguments supplied by a caller or declared in a signature."""

    _nullable: Annotation

    @override
    def generic_visit(self, node: ast.AST) -> _Problems:
        """Ignore nodes unrelated to arguments."""
        return iter(())

    @override
    def visit_arg(self, node: ast.arg) -> _Problems:
        """Reject a parameter type that accepts None."""
        hint = node.annotation
        if hint and self._nullable.visit(hint):
            yield (
                hint.lineno,
                hint.col_offset,
                "ENC400 parameter type must not allow None",
            )

    @override
    def visit_arguments(self, node: ast.arguments) -> _Problems:
        """Check positional and keyword defaults, skipping required names."""
        for value in (*node.defaults, *node.kw_defaults):
            if value:
                yield from _ARGUMENT.visit(value)

    @override
    def visit_Call(self, node: ast.Call) -> _Problems:
        """Check positional and keyword arguments at the call site."""
        for value in (*node.args, *(item.value for item in node.keywords)):
            yield from _ARGUMENT.visit(value)

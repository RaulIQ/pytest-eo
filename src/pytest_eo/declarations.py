"""Declarations that belong to no object."""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from typing import final

from typing_extensions import override

from pytest_eo.bindings import Bindings

_Problems = Iterator[tuple[int, int, str]]


@final
@dataclass(frozen=True, slots=True)
class Declarations(ast.NodeVisitor):
    """Explicit access to names outside the current scope."""

    _owner: ast.AST

    @override
    def generic_visit(self, node: ast.AST) -> _Problems:
        """Ignore statements other than global and nonlocal."""
        return iter(())

    @override
    def visit_Global(self, node: ast.Global) -> _Problems:
        """Leave direct updates to Ruff's PLW0603."""
        updates = Bindings(node.names).generic_visit(self._owner)
        if set(node.names).difference(updates):
            yield node.lineno, node.col_offset, "ENC203 global declaration"

    @override
    def visit_Nonlocal(self, node: ast.Nonlocal) -> _Problems:
        """Reject explicit access to an enclosing function's state."""
        yield node.lineno, node.col_offset, "ENC204 nonlocal declaration"

"""Global updates that Ruff already reports as PLW0603."""

import ast
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import final

from typing_extensions import override

from pytest_eo.updates import Updates


@final
@dataclass(frozen=True, slots=True)
class Bindings(ast.NodeVisitor):
    """Direct bindings of declared names in one scope, excluding unpacking."""

    _names: Sequence[str]

    @override
    def generic_visit(self, node: ast.AST) -> Iterator[str]:
        """Look through control flow within the same scope."""
        yield from Updates(self._names).visit(node)
        for child in ast.iter_child_nodes(node):
            yield from self.visit(child)

    @override
    def visit_FunctionDef(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef,
    ) -> tuple[str, ...]:
        """Count the definition alone, leaving its body in its own scope."""
        return (node.name,) if node.name in self._names else ()

    @override
    def visit_AsyncFunctionDef(
        self,
        node: ast.AsyncFunctionDef,
    ) -> tuple[str, ...]:
        """Count a coroutine definition."""
        return self.visit_FunctionDef(node)

    @override
    def visit_ClassDef(self, node: ast.ClassDef) -> tuple[str, ...]:
        """Count a class definition."""
        return self.visit_FunctionDef(node)

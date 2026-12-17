"""Observable effects in one method body."""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from typing import final

from typing_extensions import override

from pytest_eo.callee import Callee
from pytest_eo.mutation import Mutation

_CHANGES = frozenset(
    {
        "add",
        "append",
        "appendleft",
        "clear",
        "difference_update",
        "discard",
        "extend",
        "extendleft",
        "insert",
        "intersection_update",
        "pop",
        "popleft",
        "popitem",
        "remove",
        "reverse",
        "rotate",
        "setdefault",
        "sort",
        "symmetric_difference_update",
        "update",
    }
)


@final
@dataclass(frozen=True, slots=True)
class Effects(ast.NodeVisitor):
    """Changes to the receiver and returns of data in the same scope."""

    _root: str

    @override
    def generic_visit(self, node: ast.AST) -> Iterator[str]:
        """Follow both statements and expressions for direct mutations."""
        yield from Mutation(self._root).visit(node)
        call = Callee().visit(node)
        if (
            call.startswith(f"{self._root}.")
            and "(" not in call
            and call.rpartition(".")[2] in _CHANGES
        ):
            yield "change"
        for child in ast.iter_child_nodes(node):
            yield from self.visit(child)

    @override
    def visit_Return(self, node: ast.Return) -> Iterator[str]:
        """Inspect the returned expression for mutations too."""
        if node.value and ast.unparse(node.value) != "None":
            yield "data"
            yield from self.visit(node.value)

    @override
    def visit_FunctionDef(self, node: ast.FunctionDef) -> tuple[str, ...]:
        """Exclude effects of nested functions."""
        return ()

    @override
    def visit_AsyncFunctionDef(
        self, node: ast.AsyncFunctionDef
    ) -> tuple[str, ...]:
        """Exclude effects of nested coroutines."""
        return ()

    @override
    def visit_Lambda(self, node: ast.Lambda) -> tuple[str, ...]:
        """Exclude effects of a deferred expression."""
        return ()

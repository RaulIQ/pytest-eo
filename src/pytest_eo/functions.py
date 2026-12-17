"""Functions that belong to no object."""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from typing import final

from typing_extensions import override

from pytest_eo.declarations import Declarations
from pytest_eo.effects import Effects
from pytest_eo.state import State

_Problems = Iterator[tuple[int, int, str]]


@final
@dataclass(frozen=True, slots=True)
class Functions(ast.NodeVisitor):
    """Definitions in the nearest module, class or function scope."""

    _scope: str
    _owner: ast.AST

    @override
    def generic_visit(self, node: ast.AST) -> _Problems:
        """Keep the surrounding scope through control flow."""
        yield from Declarations(self._owner).visit(node)
        for child in ast.iter_child_nodes(node):
            yield from self.visit(child)

    @override
    def visit_ClassDef(self, node: ast.ClassDef) -> _Problems:
        """Treat definitions in a class as methods."""
        for item in node.body:
            yield from State("class", ()).visit(item)
        yield from Functions("class", node).generic_visit(node)

    @override
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> _Problems:
        """Apply the same rules to coroutines."""
        return self.visit_FunctionDef(node)

    @override
    def visit_FunctionDef(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> _Problems:
        """Allow module entry points and pytest callbacks."""
        if self._scope == "function":
            yield (
                node.lineno,
                node.col_offset,
                f'ENC201 function "{node.name}" must not be nested',
            )
        elif (
            self._scope == "module"
            and node.name != "main"
            and not node.name.startswith("pytest_")
            and not any(
                ast.unparse(item).partition("(")[0]
                in {"fixture", "pytest.fixture"}
                for item in node.decorator_list
            )
        ):
            yield (
                node.lineno,
                node.col_offset,
                (
                    f'ENC200 module-level function "{node.name}" '
                    "must belong to an object"
                ),
            )
        elif self._scope == "class" and {
            effect
            for receiver in (*node.args.posonlyargs, *node.args.args)[:1]
            for item in node.body
            for effect in Effects(receiver.arg).visit(item)
        } == {"data", "change"}:
            yield (
                node.lineno,
                node.col_offset,
                "ENC301 method must not change its state and return data",
            )
        yield from Functions("function", node).generic_visit(node)

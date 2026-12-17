"""ENC300: fields must not hold known mutable containers."""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from typing import final

from typing_extensions import override

from pytest_eo.annotation import Annotation
from pytest_eo.assigned import Assigned
from pytest_eo.fields import Fields
from pytest_eo.mutable import Mutable

_MUTABLE = Annotation(
    ("list", "dict", "set", "deque", "List", "Dict", "Set", "Deque")
)
_Problems = Iterator[tuple[int, int, str]]


@final
@dataclass(frozen=True, slots=True)
class State(ast.NodeVisitor):
    """Fields declared in a class or assigned by its constructor."""

    _scope: str
    _parameters: tuple[str, ...]

    @override
    def generic_visit(self, node: ast.AST) -> _Problems:
        """Ignore statements without fields."""
        return iter(())

    @override
    def visit_FunctionDef(self, node: ast.FunctionDef) -> _Problems:
        """Follow typed arguments into fields of the constructor."""
        if node.name == "__init__":
            args = node.args
            fields = State(
                "init",
                tuple(
                    arg.arg
                    for arg in (*args.posonlyargs, *args.args, *args.kwonlyargs)
                    if arg.annotation and _MUTABLE.visit(arg.annotation)
                ),
            )
            for statement in node.body:
                yield from fields.visit(statement)

    @override
    def visit_AnnAssign(self, node: ast.AnnAssign) -> _Problems:
        """Inspect the annotation and the assigned value once per field."""
        names = (
            Fields().visit(node)
            if self._scope == "class"
            else Assigned().visit(node)
        )
        if names and (
            _MUTABLE.visit(node.annotation)
            or (node.value and Mutable(self._parameters).visit(node.value))
        ):
            yield node.lineno, node.col_offset, "ENC300 field must be immutable"

    @override
    def visit_Assign(self, node: ast.Assign) -> _Problems:
        """Inspect a value assigned without a type annotation."""
        if (self._scope == "class" or Assigned().visit(node)) and Mutable(
            self._parameters
        ).visit(node.value):
            yield node.lineno, node.col_offset, "ENC300 field must be immutable"

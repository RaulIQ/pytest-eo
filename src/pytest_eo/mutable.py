"""Values that introduce a mutable container into a field."""

import ast
from dataclasses import dataclass
from typing import final

from typing_extensions import override

_CONTAINERS = frozenset({"list", "dict", "set", "deque"})


@final
@dataclass(frozen=True, slots=True)
class Mutable(ast.NodeVisitor):
    """Container literals, constructors and mutable constructor arguments."""

    _parameters: tuple[str, ...]

    @override
    def generic_visit(self, node: ast.AST) -> bool:
        """Recognize literal collections and forwarded parameters."""
        value = ast.unparse(node)
        return value.startswith(("[", "{")) or value in self._parameters

    @override
    def visit_Tuple(self, node: ast.Tuple) -> bool:
        """Inspect each member of a tuple."""
        return any(self.visit(item) for item in node.elts)

    @override
    def visit_Call(self, node: ast.Call) -> bool:
        """Recognize container construction and dataclass default factories."""
        name = ast.unparse(node.func).rpartition(".")[2]
        if name == "field":
            return any(
                (
                    item.arg == "default_factory"
                    and ast.unparse(item.value).rpartition(".")[2]
                    in _CONTAINERS
                )
                or (item.arg == "default" and self.visit(item.value))
                for item in node.keywords
            )
        return name in _CONTAINERS

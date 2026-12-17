"""Names of types held in an annotation."""

import ast
from dataclasses import dataclass
from typing import final

from typing_extensions import override


@final
@dataclass(frozen=True, slots=True)
class Annotation(ast.NodeVisitor):
    """Known types inside unions, nested containers and forward references."""

    _names: tuple[str, ...]

    @override
    def generic_visit(self, node: ast.AST) -> bool:
        """Follow union branches and tuple elements."""
        return any(self.visit(child) for child in ast.iter_child_nodes(node))

    @override
    def visit_Name(self, node: ast.Name) -> bool:
        """Recognize an unqualified type."""
        return node.id in self._names

    @override
    def visit_Attribute(self, node: ast.Attribute) -> bool:
        """Recognize a qualified type."""
        return node.attr in self._names

    @override
    def visit_Subscript(self, node: ast.Subscript) -> bool:
        """Distinguish literal values from type references."""
        name = ast.unparse(node.value).rpartition(".")[2]
        if name == "Literal":
            return any(
                ast.unparse(item) in self._names
                for item in ast.walk(node.slice)
            )
        return name not in {
            "Callable",
            "Generator",
            "AsyncGenerator",
            "type",
            "Type",
            "ClassVar",
        } and bool(self.visit(node.value) or self.visit(node.slice))

    @override
    def visit_Constant(self, node: ast.Constant) -> bool:
        """Parse quoted annotations without evaluating them."""
        found = str(node.value) in self._names
        if ast.unparse(node).startswith(("'", '"')):
            try:
                found = self.visit(ast.parse(str(node.value), mode="eval").body)
            except SyntaxError:
                return False
        return found

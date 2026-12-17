"""Direct assignments and deletions on the object itself."""

import ast
from dataclasses import dataclass
from typing import final

from typing_extensions import override


@final
@dataclass(frozen=True, slots=True)
class Mutation(ast.NodeVisitor):
    """Writes through the receiver's attributes or subscripts."""

    _root: str

    @override
    def generic_visit(self, node: ast.AST) -> tuple[str, ...]:
        """Ignore nodes without assignment targets."""
        return ()

    @override
    def visit_Assign(self, node: ast.Assign | ast.Delete) -> tuple[str, ...]:
        """Check each target of an assignment or deletion."""
        return tuple(
            "change"
            for target in node.targets
            if ast.unparse(target).startswith(
                (f"{self._root}.", f"{self._root}[")
            )
        )

    @override
    def visit_Delete(self, node: ast.Delete) -> tuple[str, ...]:
        """Recognize deleted attributes and items."""
        return self.visit_Assign(node)

    @override
    def visit_AugAssign(
        self,
        node: ast.AugAssign | ast.AnnAssign,
    ) -> tuple[str, ...]:
        """Recognize an in-place operation on the receiver."""
        if ast.unparse(node.target).startswith(
            (f"{self._root}.", f"{self._root}[")
        ):
            return ("change",)
        return ()

    @override
    def visit_AnnAssign(self, node: ast.AnnAssign) -> tuple[str, ...]:
        """Count an annotation only when it also assigns a value."""
        return self.visit_AugAssign(node) if node.value else ()

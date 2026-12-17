"""Global updates that Ruff already reports as PLW0603."""

import ast
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import final

from typing_extensions import override


@final
@dataclass(frozen=True, slots=True)
class Updates(ast.NodeVisitor):
    """Assignments, deletions and imports that update a global name."""

    _names: Sequence[str]

    @override
    def generic_visit(self, node: ast.AST) -> tuple[str, ...]:
        """Ignore statements without a direct update."""
        return ()

    @override
    def visit_Assign(self, node: ast.Assign | ast.Delete) -> Iterator[str]:
        """Select simple targets, including chained assignments."""
        return (
            name
            for target in node.targets
            if (name := ast.unparse(target)) in self._names
        )

    @override
    def visit_Delete(self, node: ast.Delete) -> Iterator[str]:
        """Count deletions as updates."""
        return self.visit_Assign(node)

    @override
    def visit_AugAssign(self, node: ast.AugAssign) -> tuple[str, ...]:
        """Count an in-place update."""
        name = ast.unparse(node.target)
        return (name,) if name in self._names else ()

    @override
    def visit_alias(self, node: ast.alias) -> tuple[str, ...]:
        """Count an imported name."""
        name = node.asname or node.name.partition(".")[0]
        return (name,) if name in self._names else ()

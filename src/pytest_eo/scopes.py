"""The lexical scopes of a Python module."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from symtable import SymbolTable, symtable
from typing import final

from typing_extensions import override


@final
@dataclass(frozen=True, slots=True)
class Scopes(Iterable[SymbolTable]):
    """Scopes in definition order when Python can resolve the names."""

    _source: str
    _filename: str

    @override
    def __iter__(self) -> Iterator[SymbolTable]:
        """Leave invalid bindings to Ruff without losing AST diagnostics."""
        try:
            root = symtable(self._source, self._filename, "exec")
        except SyntaxError:
            return
        pending = list(reversed(root.get_children()))
        while pending:
            scope = pending.pop()
            yield scope
            pending.extend(reversed(scope.get_children()))

"""The lexical scopes of a Python module."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from symtable import SymbolTable
from typing import final

from typing_extensions import override


@final
@dataclass(frozen=True, slots=True)
class Scopes(Iterable[SymbolTable]):
    """All scopes beneath a symbol table in definition order."""

    _table: SymbolTable

    @override
    def __iter__(self) -> Iterator[SymbolTable]:
        """Include scopes nested inside classes and comprehensions."""
        for child in self._table.get_children():
            yield child
            yield from Scopes(child)

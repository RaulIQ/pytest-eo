"""ENC202: functions that close over local names."""

import ast
from collections import defaultdict, deque
from collections.abc import Iterator
from dataclasses import dataclass
from symtable import SymbolTable
from typing import final

from typing_extensions import override

from pytest_eo.rule import Rule
from pytest_eo.scopes import Scopes

_Locations = Iterator[tuple[int, int, str]]


@final
@dataclass(frozen=True, slots=True)
class Closures(ast.NodeVisitor, Rule):
    """Free variables resolved by Python, paired with AST source positions."""

    _table: SymbolTable
    _tree: ast.Module

    @override
    def problems(self) -> _Locations:
        """Match functions by line and name, including consecutive lambdas."""
        positions: defaultdict[tuple[int, str], deque[int]] = defaultdict(deque)
        for line, column, name in self.visit(self._tree):
            positions[line, name].append(column)
        for scope in Scopes(self._table):
            key = scope.get_lineno(), scope.get_name()
            if not positions[key]:
                continue
            column = positions[key].popleft()
            names = tuple(
                symbol.get_name()
                for symbol in scope.get_symbols()
                if symbol.is_free() and symbol.get_name() != "__class__"
            )
            if names:
                yield key[0], column, f'ENC202 function captures "{names[0]}"'

    @override
    def generic_visit(self, node: ast.AST) -> _Locations:
        """Locate definitions inside any expression or statement."""
        for child in ast.iter_child_nodes(node):
            yield from self.visit(child)

    @override
    def visit_FunctionDef(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> _Locations:
        """Locate a named function."""
        yield node.lineno, node.col_offset, node.name
        yield from self.generic_visit(node)

    @override
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> _Locations:
        """Locate a coroutine."""
        return self.visit_FunctionDef(node)

    @override
    def visit_Lambda(self, node: ast.Lambda) -> _Locations:
        """Locate an anonymous function."""
        yield node.lineno, node.col_offset, "lambda"
        yield from self.generic_visit(node)

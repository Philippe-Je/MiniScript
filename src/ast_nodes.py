"""
ast_nodes.py  –  MiniScript Phase 1 AST Node Definitions

All six node types required by the Phase 1 spec are defined here as
plain Python dataclasses.  They are structured objects (not strings),
exactly as the spec demands.

Node hierarchy
--------------
Node                          (abstract base)
  ├── Program                 list of statements
  ├── Statements
  │     ├── AssignmentStatement   identifier = expression
  │     └── PrintStatement        print expression
  └── Expressions
        ├── BinaryExpression      left op right
        ├── IntegerLiteral        42
        └── Identifier            x
"""

from __future__ import annotations
from dataclasses import dataclass, field


# ── Abstract base ─────────────────────────────────────────────────────────────

class Node:
    """Base class for every AST node.  Provides the pretty-print helper."""

    def pretty(self, indent: int = 0) -> str:
        """
        Return an indented-tree string representation.
        Each subclass overrides this to match the required output format.
        """
        raise NotImplementedError


# ── Top-level ─────────────────────────────────────────────────────────────────

@dataclass
class Program(Node):
    """
    Root node.  Contains an ordered list of statements.

    Required output:
        Program
          AssignmentStatement
            ...
          PrintStatement
            ...
    """
    statements: list[Node] = field(default_factory=list)

    def pretty(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Program"]
        for stmt in self.statements:
            lines.append(stmt.pretty(indent + 1))
        return "\n".join(lines)


# ── Statements ────────────────────────────────────────────────────────────────

@dataclass
class AssignmentStatement(Node):
    """
    identifier = expression ;

    Required output:
        AssignmentStatement
          Identifier(x)
          <expression node>
    """
    identifier: Identifier
    expression: Node

    def pretty(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [
            f"{pad}AssignmentStatement",
            self.identifier.pretty(indent + 1),
            self.expression.pretty(indent + 1),
        ]
        return "\n".join(lines)


@dataclass
class PrintStatement(Node):
    """
    print expression ;

    Required output:
        PrintStatement
          <expression node>
    """
    expression: Node

    def pretty(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [
            f"{pad}PrintStatement",
            self.expression.pretty(indent + 1),
        ]
        return "\n".join(lines)


# ── Expressions ───────────────────────────────────────────────────────────────

@dataclass
class BinaryExpression(Node):
    """
    left operator right

    operator is stored as a plain string: '+', '-', '*', or '/'.

    Required output:
        BinaryExpression(+)
          <left node>
          <right node>
    """
    left:     Node
    operator: str
    right:    Node

    def pretty(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [
            f"{pad}BinaryExpression({self.operator})",
            self.left.pretty(indent + 1),
            self.right.pretty(indent + 1),
        ]
        return "\n".join(lines)


@dataclass
class IntegerLiteral(Node):
    """
    A non-negative integer value, e.g. 42.

    Required output:
        IntegerLiteral(42)
    """
    value: int

    def pretty(self, indent: int = 0) -> str:
        pad = "  " * indent
        return f"{pad}IntegerLiteral({self.value})"


@dataclass
class Identifier(Node):
    """
    A variable name, e.g. x.

    Required output:
        Identifier(x)
    """
    name: str

    def pretty(self, indent: int = 0) -> str:
        pad = "  " * indent
        return f"{pad}Identifier({self.name})"

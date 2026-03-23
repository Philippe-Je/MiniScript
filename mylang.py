#!/usr/bin/env python3
"""
mylang  –  MiniScript Phase 1 CLI

Usage:
    python mylang.py lex   <file.ms>   # tokenize and print token stream
    python mylang.py parse <file.ms>   # parse and print the AST

The script is also installable as a console script called `mylang`
(see README for instructions).
"""

import sys
import os

# Ensure src/ is on the path regardless of where this script is invoked from
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from lexer  import Lexer,  LexError
from parser import Parser, ParseError


# ── helpers ───────────────────────────────────────────────────────────────────

def _read_file(path: str) -> str:
    """Read source file and return its contents, or exit with an error."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        sys.exit(f"Error: file not found: {path}")
    except OSError as exc:
        sys.exit(f"Error reading {path}: {exc}")


# ── commands ──────────────────────────────────────────────────────────────────

def cmd_lex(source_path: str) -> None:
    """
    Tokenize the source file and print one token per line.

    Output format (matches the Phase 1 spec example):
        PRINT(print)
        IDENTIFIER(x)
        EQUAL(=)
        INTEGER(5)
        SEMICOLON(;)
        EOF
    """
    source = _read_file(source_path)
    try:
        tokens = Lexer(source).tokenize()
    except LexError as exc:
        sys.exit(f"Lex error: {exc}")

    for tok in tokens:
        print(tok)


def cmd_parse(source_path: str) -> None:
    """
    Tokenize and parse the source file, then print the AST in
    indented-tree format.

    Output format (matches the Phase 1 spec example):
        Program
          AssignmentStatement
            Identifier(x)
            IntegerLiteral(5)
          PrintStatement
            BinaryExpression(+)
              Identifier(x)
              IntegerLiteral(2)
    """
    source = _read_file(source_path)
    try:
        tokens = Lexer(source).tokenize()
    except LexError as exc:
        sys.exit(f"Lex error: {exc}")

    try:
        ast = Parser(tokens).parse()
    except ParseError as exc:
        sys.exit(f"Parse error: {exc}")

    print(ast.pretty())


# ── entry point ───────────────────────────────────────────────────────────────

USAGE = """\
MiniScript Phase 1 – Lexer & Parser

Usage:
    python mylang.py lex   <file.ms>
    python mylang.py parse <file.ms>

Commands:
    lex    Print the token stream produced by the lexer.
    parse  Print the abstract syntax tree produced by the parser.
"""


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(USAGE)

    command, path = sys.argv[1], sys.argv[2]

    if command == "lex":
        cmd_lex(path)
    elif command == "parse":
        cmd_parse(path)
    else:
        sys.exit(f"Unknown command {command!r}.\n\n{USAGE}")


if __name__ == "__main__":
    main()

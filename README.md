# MiniScript — Phase 1: Lexer & Parser

CSC321 Language Implementation Project  
**Language:** MiniScript  
**Phase:** 1 — Lexical Analysis & Parsing  
**Implementation Language:** Python 3  

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Repository Structure](#repository-structure)
3. [How to Run](#how-to-run)
4. [Grammar](#grammar)
5. [Token Types](#token-types)
6. [AST Node Types](#ast-node-types)
7. [Architecture](#architecture)
8. [Test Cases](#test-cases)
9. [Error Behavior](#error-behavior)

---

## Quick Start

No external dependencies. Python 3.10+ is required (uses `match`-free
pattern and `str | None` union syntax introduced in 3.10).

```bash
# Clone / unzip the project, then:
cd miniscript

# Tokenize a file
python mylang.py lex tests/valid_01.ms

# Parse a file and print the AST
python mylang.py parse tests/valid_01.ms
```

---

## Repository Structure

```
miniscript/
├── mylang.py            # CLI entry point  (run this)
├── src/
│   ├── __init__.py
│   ├── lexer.py         # Lexer: source text → token list
│   ├── ast_nodes.py     # AST node dataclasses
│   └── parser.py        # Parser: token list → AST
├── tests/
│   ├── valid_01.ms  …  valid_10.ms    # 10 valid programs
│   └── invalid_01.ms … invalid_05.ms  # 5 programs that must fail
└── README.md
```

---

## How to Run

### `lex` command

```
python mylang.py lex <file.ms>
```

Prints one token per line in the format `TOKENTYPE(value)`.  
The final token is always `EOF` (no parentheses).

**Example** — given `tests/valid_01.ms`:
```
x = 5;
print x;
```

Output:
```
IDENTIFIER(x)
EQUAL(=)
INTEGER(5)
SEMICOLON(;)
PRINT(print)
IDENTIFIER(x)
SEMICOLON(;)
EOF
```

---

### `parse` command

```
python mylang.py parse <file.ms>
```

Tokenizes, parses, and prints the AST as an indented tree.  
Each level of nesting is indented by two spaces.

**Example** — given `tests/valid_04.ms`:
```
x = 1;
y = x + 2;
print y;
```

Output:
```
Program
  AssignmentStatement
    Identifier(x)
    IntegerLiteral(1)
  AssignmentStatement
    Identifier(y)
    BinaryExpression(+)
      Identifier(x)
      IntegerLiteral(2)
  PrintStatement
    Identifier(y)
```

---

## Grammar

Implemented exactly as specified in the Phase 1 document (EBNF):

```
program    →  statement* EOF
statement  →  assignment | print_stmt
assignment →  IDENTIFIER '=' expression ';'
print_stmt →  'print' expression ';'
expression →  term ( ('+' | '-') term )*
term       →  factor ( ('*' | '/') factor )*
factor     →  INTEGER | IDENTIFIER | '(' expression ')'
```

**Precedence** (low → high):

| Level | Operators | Associativity |
|-------|-----------|---------------|
| 1     | `+`  `-`  | Left          |
| 2     | `*`  `/`  | Left          |
| 3     | `()` literals | —          |

---

## Token Types

| Token type  | Example source text | Notes                        |
|-------------|---------------------|------------------------------|
| `INTEGER`   | `42`, `0`, `1000`   | One or more decimal digits   |
| `IDENTIFIER`| `x`, `total1`       | Letter/underscore start, then alphanumeric/underscore |
| `PLUS`      | `+`                 |                              |
| `MINUS`     | `-`                 |                              |
| `STAR`      | `*`                 |                              |
| `SLASH`     | `/`                 |                              |
| `EQUAL`     | `=`                 |                              |
| `SEMICOLON` | `;`                 |                              |
| `LPAREN`    | `(`                 |                              |
| `RPAREN`    | `)`                 |                              |
| `PRINT`     | `print`             | Reserved keyword             |
| `EOF`       | —                   | Synthetic end-of-file token  |

Whitespace (spaces, tabs, newlines) is ignored.  
`//` single-line comments are also ignored.  
Any unrecognized character causes an immediate `LexError`.

---

## AST Node Types

| Node                 | Fields                              | Example source          |
|----------------------|-------------------------------------|-------------------------|
| `Program`            | `statements: list[Node]`            | entire file             |
| `AssignmentStatement`| `identifier`, `expression`          | `x = 5;`                |
| `PrintStatement`     | `expression`                        | `print x;`              |
| `BinaryExpression`   | `left`, `operator: str`, `right`    | `x + 2`, `a * b`        |
| `IntegerLiteral`     | `value: int`                        | `42`                    |
| `Identifier`         | `name: str`                         | `x`, `total1`           |

All nodes are Python `dataclass` instances — structured objects, not strings.

---

## Architecture

```
Source text  (str)
     │
     ▼
  Lexer                  src/lexer.py
  • Hand-written single-pass scanner
  • Tracks line numbers for error messages
  • Returns list[Token]
     │
     ▼
  Token list             src/lexer.py  (Token / TokenType)
     │
     ▼
  Parser                 src/parser.py
  • Hand-written recursive descent
  • One method per grammar rule
  • Builds AST bottom-up
     │
     ▼
  AST                    src/ast_nodes.py
  • Six dataclass node types
  • .pretty(indent) on each node for tree output
     │
     ▼
  CLI (mylang.py)
  • `lex`   → prints token stream
  • `parse` → prints AST tree
```

### Key design decisions

- **Separate modules** for lexer, AST nodes, and parser keep each component
  focused and independently testable.
- **Line numbers** are stored on every `Token` so error messages always
  report the exact source line.
- **`pretty(indent)`** is a method on every AST node rather than a
  standalone visitor, keeping pretty-printing logic co-located with
  each node's definition.
- **No evaluation in Phase 1** — the parser only builds and prints the
  tree; no variables are stored and no arithmetic is performed.

---

## Test Cases

### Valid programs (`tests/valid_*.ms`)

| File          | What it tests                                      |
|---------------|----------------------------------------------------|
| `valid_01.ms` | Simple assignment and print                        |
| `valid_02.ms` | Operator precedence: `*` before `+`                |
| `valid_03.ms` | Parentheses override precedence                    |
| `valid_04.ms` | Two variables; second references first             |
| `valid_05.ms` | Subtraction and division together                  |
| `valid_06.ms` | Deeply nested parentheses                          |
| `valid_07.ms` | Multiple assignments and multiple prints           |
| `valid_08.ms` | Expressions directly inside `print` (no assignment)|
| `valid_09.ms` | Left-associativity: `10 - 3 - 2` = `(10-3)-2 = 5` |
| `valid_10.ms` | Longer program; multi-statement real-world example |

### Invalid programs (`tests/invalid_*.ms`)

| File           | Error                              | Expected message excerpt           |
|----------------|------------------------------------|------------------------------------|
| `invalid_01.ms`| Missing semicolon after assignment | `expected SEMICOLON but got PRINT` |
| `invalid_02.ms`| Missing closing parenthesis        | `expected RPAREN but got SEMICOLON`|
| `invalid_03.ms`| Assignment with no RHS expression  | `expected integer, identifier, or '('` |
| `invalid_04.ms`| Illegal character `@`              | `Unexpected character '@'`         |
| `invalid_05.ms`| `print` with no expression         | `expected integer, identifier, or '('` |

---

## Error Behavior

- **Lex errors** — unknown character → prints `Lex error: ...` to stderr, exits with code 1.
- **Parse errors** — grammar violation → prints `Parse error: Line N: ...` to stderr, exits with code 1.
- **No error recovery** — program stops at the first error (as required by Phase 1 spec).

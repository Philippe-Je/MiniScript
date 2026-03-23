# How MiniScript Phase 1 Works A Plain English Guide

This document explains everything about the project: what each file does, how the
commands work, what a source file / token stream / AST actually are, and how the
whole thing satisfies the Phase 1 assignment requirements. Written for someone who
has never built a language tool before.

---

## The Big Picture — What Are We Even Building?

The assignment asks you to build the **front end of a programming language**.

When you write code in Python or Java, a lot of invisible machinery runs before your
program actually does anything. The very first two steps of that machinery are:

1. **Lexing** — read the raw text of your code and chop it into labeled pieces
2. **Parsing** — take those labeled pieces and figure out the structure / meaning

That is exactly what Phase 1 asks for: a working lexer and a working parser,
exposed through a command-line tool.

No execution happens in Phase 1. You are not running the code. You are just reading
it and understanding its structure — like a human reading a sentence and identifying
the subject, verb, and object before deciding what to do with it.

---

## Three Key Concepts Explained

### What is a Source File?

A source file is just a plain text file that contains code written in your language.
In this project the files have the `.ms` extension (short for MiniScript), but they
are literally just text — you could open them in Notepad.

For example, `tests/valid_01.ms` contains:

```
x = 5;
print x;
```

That is the "source". Everything else the project does starts from reading that text.

---

### What is a Token Stream?

Imagine you hand a page of English text to someone and ask them to circle every word
and label it: "this word is a noun", "this is a verb", "this is a number", etc.
That is what the **lexer** does to source code.

A **token** is one labeled chunk of source code. A **token stream** is the full
ordered list of tokens produced from the whole file.

For `x = 5;` the token stream is:

```
IDENTIFIER(x)    ← the name "x"
EQUAL(=)         ← the equals sign
INTEGER(5)       ← the number 5
SEMICOLON(;)     ← the semicolon
```

Each token has two parts:
- A **type** — what kind of thing it is (`INTEGER`, `IDENTIFIER`, `PRINT`, etc.)
- A **value** — the exact text from the source (`x`, `=`, `5`, `;`)

The token stream is useful because later stages (the parser) do not need to think
about spaces, comments, or raw characters at all. They just see a clean list of
labeled pieces.

---

### What is an AST?

AST stands for **Abstract Syntax Tree**. After the parser reads the token stream, it
builds a tree that represents the *structure and meaning* of the program.

Think of it like diagramming a sentence in English class. The sentence
"The dog chased the cat" becomes a tree: sentence → (subject: "the dog") + 
(verb: "chased") + (object: "the cat"). The tree captures the *relationships*
between words, not just the words in order.

For `x = 5;` the AST is:

```
AssignmentStatement
  Identifier(x)
  IntegerLiteral(5)
```

This tree says: "there is an assignment; the thing being assigned to is named x;
the value being assigned is the integer 5." All the raw punctuation (`=`, `;`) has
been absorbed — it is no longer in the tree because it served its structural purpose
and is no longer needed.

For something more complex like `x = 3 + 4 * 5;`:

```
AssignmentStatement
  Identifier(x)
  BinaryExpression(+)
    IntegerLiteral(3)
    BinaryExpression(*)
      IntegerLiteral(4)
      IntegerLiteral(5)
```

Notice that `*` is *deeper* in the tree than `+`. That is how operator precedence
is encoded — deeper means it gets evaluated first. The tree structure itself
captures the math rules without needing parentheses.

---

## The Pipeline — How Data Flows Through the Project

```
Source file (.ms)
      ↓
    Lexer          reads raw text → produces list of Token objects
      ↓
  Token list
      ↓
   Parser          reads tokens → produces a tree of AST node objects
      ↓
    AST
      ↓
  .pretty()        walks the tree → produces the indented text you see printed
```

Each arrow is a clean handoff. The lexer knows nothing about trees. The parser
knows nothing about raw characters. Each piece does one job.

---

## File-by-File Explanation

### `mylang.py` — The Entry Point (the file you actually run)

This is the only file you ever call directly:

```
python3 mylang.py lex tests/valid_01.ms
python3 mylang.py parse tests/valid_01.ms
```

**What it does:**
- Reads the command-line arguments (`sys.argv`) to know which command was given
  and which file to process
- Reads the source file from disk
- Calls the Lexer to get tokens
- For `parse`, also calls the Parser to get an AST
- Prints the result
- If anything goes wrong (bad file, lex error, parse error) it exits with a
  clear error message

**How the command works syntactically:**

```
python3   mylang.py   lex   tests/valid_01.ms
  ↑           ↑        ↑           ↑
Python    the script  the       the file
itself    to run     command    to process
```

Inside the script, `sys.argv` is a list:
- `sys.argv[0]` → `"mylang.py"` (always the script name itself)
- `sys.argv[1]` → `"lex"` or `"parse"` (the command)
- `sys.argv[2]` → `"tests/valid_01.ms"` (the file path)

The script checks `sys.argv[1]` and calls either `cmd_lex()` or `cmd_parse()`.

**The path setup lines explained:**

```python
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
```

This is the line that lets `from lexer import Lexer` work. Here is what each part does:

- `__file__` — Python's built-in name for "the path to the current script"
  (i.e., the path to `mylang.py`)
- `os.path.abspath(...)` — converts that to a full absolute path so it works
  no matter where you run the script from
- `os.path.dirname(...)` — strips the filename, leaving just the folder
  (e.g., `/Users/you/Downloads/miniscript`)
- `os.path.join(..., "src")` — adds `/src` to the end, giving
  `/Users/you/Downloads/miniscript/src`
- `sys.path.insert(0, ...)` — tells Python "look in this folder first when
  searching for modules to import"

Without this, `from lexer import Lexer` would fail because Python would not know
where to find `lexer.py`. With it, Python finds `src/lexer.py` automatically.

---

### `src/lexer.py` — The Lexer

**Responsible for:** reading raw source text and producing a list of Token objects.

**How it works step by step:**

1. You create a `Lexer` with a source string and call `.tokenize()`
2. It scans the string character by character using an internal position counter
3. At each position it asks: what kind of thing starts here?
   - A digit? → read digits until a non-digit, make an `INTEGER` token
   - A letter? → read letters/digits until it stops, make an `IDENTIFIER` token
     (or a `PRINT` token if the word is `"print"`)
   - A `+`, `-`, `*`, `/`, `=`, `;`, `(`, `)` ? → make the matching token immediately
   - A space, tab, or newline? → skip it, move on
   - A `//`? → skip to end of line (comment)
   - Anything else? → crash with a `LexError`
4. When the source runs out, emit an `EOF` token

**The `Token` dataclass:**

```python
@dataclass
class Token:
    type:  TokenType   # e.g. TokenType.INTEGER
    value: str         # e.g. "42"
    line:  int         # e.g. 3   (which line of the source file)
```

The `line` field exists purely for error messages. If the parser hits a problem,
it can say "Line 4: expected SEMICOLON" instead of just "something went wrong".

**The `TokenType` enum:**

An enum is a set of named constants. `TokenType.PLUS` is just a named value that
means "this token is a plus sign". Using an enum instead of raw strings means a
typo like `TokenType.PLSU` is caught immediately as an error, whereas comparing
strings like `"PLSU" == "PLUS"` would silently fail.

---

### `src/ast_nodes.py` — The AST Node Definitions

**Responsible for:** defining what the tree nodes look like as Python objects.

This file does not do any processing. It is purely definitions — like a blueprint.
It says: "an `AssignmentStatement` is an object that has two fields: an
`identifier` and an `expression`."

**The six required node types:**

| Node | What it represents | Example source |
|---|---|---|
| `Program` | The whole file — holds a list of statements | entire `.ms` file |
| `AssignmentStatement` | One `name = expression;` statement | `x = 5;` |
| `PrintStatement` | One `print expression;` statement | `print x;` |
| `BinaryExpression` | A math operation with left, operator, right | `x + 2` |
| `IntegerLiteral` | A plain integer number | `42` |
| `Identifier` | A variable name | `x` |

**Why dataclasses?**

A `@dataclass` is a Python shortcut that automatically creates `__init__`,
`__repr__`, and other boilerplate for a class. Instead of writing:

```python
class IntegerLiteral:
    def __init__(self, value):
        self.value = value
```

You write:

```python
@dataclass
class IntegerLiteral(Node):
    value: int
```

Same result, much less code.

**The `.pretty(indent)` method:**

Every node has a `.pretty(indent=0)` method that returns its indented-tree string.
The `indent` parameter controls how many levels deep the node is. Each level adds
two spaces. A `Program` calls `.pretty(indent+1)` on each of its children, which
call `.pretty(indent+1)` on their children, and so on — this is called recursion,
and it is how a tree prints itself without any outside help.

---

### `src/parser.py` — The Parser

**Responsible for:** reading the token list and building an AST.

This is the most complex file. It implements a technique called **recursive descent
parsing**, where each grammar rule becomes one Python method, and the methods call
each other.

**The grammar (from the assignment spec):**

```
program    →  statement* EOF
statement  →  assignment | print_stmt
assignment →  IDENTIFIER '=' expression ';'
print_stmt →  'print' expression ';'
expression →  term ( ('+' | '-') term )*
term       →  factor ( ('*' | '/') factor )*
factor     →  INTEGER | IDENTIFIER | '(' expression ')'
```

Read this like a recipe. `program` is made of zero or more `statement`s followed by
`EOF`. A `statement` is either an `assignment` or a `print_stmt`. And so on.

**How each method works:**

- `_parse_program()` — loops calling `_parse_statement()` until it sees EOF
- `_parse_statement()` — looks at the current token: `PRINT`? call
  `_parse_print_stmt()`. `IDENTIFIER`? call `_parse_assignment()`. Anything else?
  error.
- `_parse_assignment()` — expects IDENTIFIER, then `=`, then an expression, then `;`
- `_parse_print_stmt()` — expects `print`, then an expression, then `;`
- `_parse_expression()` — parses a term, then keeps eating `+` or `-` and more terms
- `_parse_term()` — parses a factor, then keeps eating `*` or `/` and more factors
- `_parse_factor()` — handles the innermost things: a number, a name, or a
  parenthesized expression

**Why `expression` → `term` → `factor` instead of one big method?**

This three-level structure is how precedence is built in. Because `term` (which
handles `*` and `/`) is called *inside* `expression` (which handles `+` and `-`),
multiplication and division naturally get resolved first. It is not a trick — it
follows directly from the grammar structure.

**The `_expect()` helper:**

```python
def _expect(self, expected: TokenType) -> Token:
```

This method checks that the current token is the type you expect, consumes it, and
returns it. If the token is the wrong type, it raises a `ParseError` immediately
with a helpful message. This is used constantly: "I expect to see a SEMICOLON here;
if I don't, something is wrong."

---

### `src/__init__.py` — The Empty File

This file has nothing in it and you never need to touch it. So why does it exist?

In Python, a folder can only be used as a **package** (a collection of importable
modules) if it contains a file called `__init__.py`. Without it, Python treats the
folder as a plain directory, not a package, and some import mechanisms break.

By placing an empty `__init__.py` in `src/`, you are telling Python:
"this folder is a proper Python package." It does not need to contain any code —
its existence alone is the signal. Think of it like a flag planted in the ground.

In newer Python (3.3+) this is less strictly required, but including it is
standard practice and avoids edge cases. It is one of those things every Python
project has, even though it looks like it does nothing.

---

### `tests/valid_01.ms` through `tests/valid_10.ms` — Valid Test Programs

Ten programs that are correctly written MiniScript. The lexer and parser should
both handle these without errors. Each one tests a specific feature:

| File | What it tests |
|---|---|
| `valid_01.ms` | Simplest possible program: assign and print |
| `valid_02.ms` | Operator precedence: `3 + 4 * 5` → `*` binds tighter |
| `valid_03.ms` | Parentheses override precedence: `(3 + 4) * 5` |
| `valid_04.ms` | Two variables; second uses the first |
| `valid_05.ms` | Subtraction and division together |
| `valid_06.ms` | Deeply nested parentheses |
| `valid_07.ms` | Many assignments and many prints |
| `valid_08.ms` | Expressions directly inside `print` (no intermediate variable) |
| `valid_09.ms` | Left-associativity: `10 - 3 - 2` = `(10-3)-2`, not `10-(3-2)` |
| `valid_10.ms` | Longer realistic program with multiple related variables |

---

### `tests/invalid_01.ms` through `tests/invalid_05.ms` — Invalid Test Programs

Five programs that are broken. The lexer or parser should reject them with a clear
error message. This proves the tool correctly enforces the language rules.

| File | What is wrong | Error produced |
|---|---|---|
| `invalid_01.ms` | Missing semicolon after assignment | `expected SEMICOLON but got PRINT` |
| `invalid_02.ms` | Missing closing parenthesis | `expected RPAREN but got SEMICOLON` |
| `invalid_03.ms` | `x = ;` — no expression after `=` | `expected integer, identifier, or '('` |
| `invalid_04.ms` | Illegal character `@` | `Unexpected character '@'` |
| `invalid_05.ms` | `print ;` — no expression to print | `expected integer, identifier, or '('` |

---

## How This Satisfies the Assignment Requirements

The Phase 1 spec asked for four things. Here is exactly how each one is met:

**1. Read a source file**
→ `mylang.py` opens and reads whatever `.ms` file you pass on the command line.

**2. Produce a correct token stream**
→ `python3 mylang.py lex <file>` runs `src/lexer.py`, which scans the source
and prints one token per line in the required format: `TOKENTYPE(value)`.

**3. Produce a correct AST**
→ `python3 mylang.py parse <file>` runs `src/parser.py`, which builds the tree
using the exact grammar from the spec, then calls `.pretty()` to print it in the
required indented-tree format.

**4. Stop with a simple error message on failure**
→ Any `LexError` or `ParseError` is caught and printed to the terminal with a
line number, then the program exits. No recovery is attempted (as specified).

The required grammar, token types, AST node types, CLI commands, and output
formats all match the spec exactly.

---

## Glossary

| Term | Plain English meaning |
|---|---|
| Source file | A text file containing code in your language |
| Token | One labeled chunk of source code (e.g. `INTEGER(5)`) |
| Token stream | The full ordered list of tokens for a program |
| Lexer | The part that reads raw text and produces tokens |
| AST | Abstract Syntax Tree — a tree representing the structure of a program |
| Parser | The part that reads tokens and builds an AST |
| Recursive descent | A parsing technique where each grammar rule = one function |
| Grammar | A set of rules defining what valid programs look like |
| Precedence | The rule that `*` is calculated before `+` etc. |
| Dataclass | A Python shortcut for defining simple data-holding objects |
| Enum | A set of named constants (like `TokenType.PLUS`) |
| `sys.path` | Python's list of folders to search when importing modules |
| `__init__.py` | An empty file that marks a folder as a Python package |
| EOF | End Of File — a synthetic token marking the end of the token stream |
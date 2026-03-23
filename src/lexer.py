"""
lexer.py  –  MiniScript Phase 1 Lexer
Converts a source string into a flat list of Token objects.

Token types (exactly as required by the Phase 1 spec):
    INTEGER  IDENTIFIER  PLUS  MINUS  STAR  SLASH
    EQUAL  SEMICOLON  LPAREN  RPAREN  PRINT  EOF
"""

from dataclasses import dataclass
from enum import Enum, auto


# ── Token types ──────────────────────────────────────────────────────────────

class TokenType(Enum):
    # Literals
    INTEGER    = auto()
    IDENTIFIER = auto()
    # Operators
    PLUS       = auto()
    MINUS      = auto()
    STAR       = auto()
    SLASH      = auto()
    # Punctuation
    EQUAL      = auto()
    SEMICOLON  = auto()
    LPAREN     = auto()
    RPAREN     = auto()
    # Keyword
    PRINT      = auto()
    # Sentinel
    EOF        = auto()


# ── Token dataclass ───────────────────────────────────────────────────────────

@dataclass
class Token:
    type:  TokenType
    value: str        # raw source text for this token
    line:  int        # 1-based line number (for error messages)

    def __str__(self) -> str:
        """Format used by `mylang lex` output, e.g. INTEGER(42)"""
        if self.type == TokenType.EOF:
            return "EOF"
        return f"{self.type.name}({self.value})"


# ── Single-character lookup table ─────────────────────────────────────────────

_SINGLE: dict[str, TokenType] = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "/": TokenType.SLASH,
    "=": TokenType.EQUAL,
    ";": TokenType.SEMICOLON,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
}

# Reserved keywords
_KEYWORDS: dict[str, TokenType] = {
    "print": TokenType.PRINT,
}


# ── Errors ────────────────────────────────────────────────────────────────────

class LexError(Exception):
    """Raised for any character the lexer cannot handle."""


# ── Lexer ─────────────────────────────────────────────────────────────────────

class Lexer:
    """
    Hand-written single-pass lexer.

    Usage:
        tokens = Lexer(source_text).tokenize()
    """

    def __init__(self, source: str) -> None:
        self._src  = source
        self._pos  = 0      # current index into _src
        self._line = 1      # current line number (1-based)

    # ── public API ────────────────────────────────────────────────────────────

    def tokenize(self) -> list[Token]:
        """Return every token, including the final EOF sentinel."""
        tokens: list[Token] = []
        while True:
            tok = self._next_token()
            tokens.append(tok)
            if tok.type == TokenType.EOF:
                break
        return tokens

    # ── internal helpers ──────────────────────────────────────────────────────

    def _peek(self) -> str | None:
        """Return current character without advancing, or None at end-of-source."""
        if self._pos >= len(self._src):
            return None
        return self._src[self._pos]

    def _advance(self) -> str:
        """Consume and return the current character; track newlines."""
        ch = self._src[self._pos]
        self._pos += 1
        if ch == "\n":
            self._line += 1
        return ch

    def _skip_whitespace_and_comments(self) -> None:
        """
        Skip blanks, tabs, and newlines.
        Also skips  // ...  single-line comments so test files can
        contain explanatory notes without confusing the lexer.
        """
        while (ch := self._peek()) is not None:
            if ch in " \t\r\n":
                self._advance()
            elif ch == "/" and self._pos + 1 < len(self._src) and self._src[self._pos + 1] == "/":
                # consume to end of line
                while (c := self._peek()) is not None and c != "\n":
                    self._advance()
            else:
                break

    def _read_integer(self) -> Token:
        """Consume a run of digits and return an INTEGER token."""
        start_line = self._line
        buf: list[str] = []
        while (ch := self._peek()) is not None and ch.isdigit():
            buf.append(self._advance())
        return Token(TokenType.INTEGER, "".join(buf), start_line)

    def _read_identifier_or_keyword(self) -> Token:
        """
        Consume  [A-Za-z_][A-Za-z0-9_]*  and return IDENTIFIER or a keyword token.
        """
        start_line = self._line
        buf: list[str] = []
        while (ch := self._peek()) is not None and (ch.isalnum() or ch == "_"):
            buf.append(self._advance())
        word = "".join(buf)
        tok_type = _KEYWORDS.get(word, TokenType.IDENTIFIER)
        return Token(tok_type, word, start_line)

    def _next_token(self) -> Token:
        """Skip whitespace/comments, then produce and return the next token."""
        self._skip_whitespace_and_comments()

        if self._peek() is None:
            return Token(TokenType.EOF, "", self._line)

        start_line = self._line
        ch = self._peek()

        # Integer literal
        if ch.isdigit():
            return self._read_integer()

        # Identifier or keyword
        if ch.isalpha() or ch == "_":
            return self._read_identifier_or_keyword()

        # Single-character operator / punctuation
        if ch in _SINGLE:
            self._advance()
            return Token(_SINGLE[ch], ch, start_line)

        # Unknown character — hard stop as required by spec
        self._advance()  # consume so the position moves forward
        raise LexError(f"Unexpected character {ch!r} at line {start_line}")

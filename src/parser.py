"""
parser.py  –  MiniScript Phase 1 Parser
Consumes a token list (from the Lexer) and builds an AST.

Grammar implemented (verbatim from the Phase 1 spec):

    program    → statement* EOF
    statement  → assignment | print_stmt
    assignment → IDENTIFIER '=' expression ';'
    print_stmt → 'print' expression ';'
    expression → term (('+' | '-') term)*
    term       → factor (('*' | '/') factor)*
    factor     → INTEGER | IDENTIFIER | '(' expression ')'

Precedence (low → high):
    +  -          (left-associative, handled in expression)
    *  /          (left-associative, handled in term)
    ()  literals  (handled in factor)
"""

from lexer    import Token, TokenType
from ast_nodes import (
    Node, Program,
    AssignmentStatement, PrintStatement,
    BinaryExpression, IntegerLiteral, Identifier,
)


# ── Error ─────────────────────────────────────────────────────────────────────

class ParseError(Exception):
    """Raised when the token stream does not match the grammar."""


# ── Parser ────────────────────────────────────────────────────────────────────

class Parser:
    """
    Hand-written recursive descent parser.

    Usage:
        ast = Parser(tokens).parse()
    """

    def __init__(self, tokens: list[Token]) -> None:
        self._tokens = tokens
        self._pos    = 0       # index of the current (unconsumed) token

    # ── public API ────────────────────────────────────────────────────────────

    def parse(self) -> Program:
        """Entry point: parse the full token stream and return a Program node."""
        program = self._parse_program()
        return program

    # ── helpers ───────────────────────────────────────────────────────────────

    def _current(self) -> Token:
        """Return the current token without consuming it."""
        return self._tokens[self._pos]

    def _peek_type(self) -> TokenType:
        """Return the type of the current token."""
        return self._current().type

    def _advance(self) -> Token:
        """Consume and return the current token."""
        tok = self._tokens[self._pos]
        if tok.type != TokenType.EOF:
            self._pos += 1
        return tok

    def _expect(self, expected: TokenType) -> Token:
        """
        Consume the current token if its type matches `expected`.
        Raises ParseError otherwise.
        """
        tok = self._current()
        if tok.type != expected:
            raise ParseError(
                f"Line {tok.line}: expected {expected.name} "
                f"but got {tok.type.name}({tok.value!r})"
            )
        return self._advance()

    # ── grammar rules (one method per rule) ──────────────────────────────────

    def _parse_program(self) -> Program:
        """program → statement* EOF"""
        statements: list[Node] = []
        while self._peek_type() != TokenType.EOF:
            statements.append(self._parse_statement())
        self._expect(TokenType.EOF)
        return Program(statements)

    def _parse_statement(self) -> Node:
        """statement → assignment | print_stmt"""
        if self._peek_type() == TokenType.PRINT:
            return self._parse_print_stmt()
        if self._peek_type() == TokenType.IDENTIFIER:
            return self._parse_assignment()
        # Anything else is a syntax error
        tok = self._current()
        raise ParseError(
            f"Line {tok.line}: unexpected token {tok.type.name}({tok.value!r}) "
            f"– expected a statement (assignment or print)"
        )

    def _parse_assignment(self) -> AssignmentStatement:
        """assignment → IDENTIFIER '=' expression ';'"""
        name_tok  = self._expect(TokenType.IDENTIFIER)
        self._expect(TokenType.EQUAL)
        expr      = self._parse_expression()
        self._expect(TokenType.SEMICOLON)
        return AssignmentStatement(
            identifier = Identifier(name_tok.value),
            expression = expr,
        )

    def _parse_print_stmt(self) -> PrintStatement:
        """print_stmt → 'print' expression ';'"""
        self._expect(TokenType.PRINT)
        expr = self._parse_expression()
        self._expect(TokenType.SEMICOLON)
        return PrintStatement(expression=expr)

    def _parse_expression(self) -> Node:
        """expression → term (('+' | '-') term)*"""
        left = self._parse_term()
        while self._peek_type() in (TokenType.PLUS, TokenType.MINUS):
            op_tok = self._advance()
            right  = self._parse_term()
            left   = BinaryExpression(left, op_tok.value, right)
        return left

    def _parse_term(self) -> Node:
        """term → factor (('*' | '/') factor)*"""
        left = self._parse_factor()
        while self._peek_type() in (TokenType.STAR, TokenType.SLASH):
            op_tok = self._advance()
            right  = self._parse_factor()
            left   = BinaryExpression(left, op_tok.value, right)
        return left

    def _parse_factor(self) -> Node:
        """factor → INTEGER | IDENTIFIER | '(' expression ')'"""
        tok = self._current()

        if tok.type == TokenType.INTEGER:
            self._advance()
            return IntegerLiteral(int(tok.value))

        if tok.type == TokenType.IDENTIFIER:
            self._advance()
            return Identifier(tok.value)

        if tok.type == TokenType.LPAREN:
            self._advance()                     # consume '('
            expr = self._parse_expression()
            self._expect(TokenType.RPAREN)      # consume ')'
            return expr

        raise ParseError(
            f"Line {tok.line}: expected integer, identifier, or '(' "
            f"but got {tok.type.name}({tok.value!r})"
        )

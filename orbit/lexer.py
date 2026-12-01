
from dataclasses import dataclass


@dataclass
class Token:
    type: str
    value: object
    line: int
    column: int


KEYWORDS = {
    "show": "SHOW",
    "if": "IF",
    "else": "ELSE",
    "elif": "ELIF",
    "while": "WHILE",
    "repeat": "REPEAT",
    "for": "FOR",
    "in": "IN",
    "break": "BREAK",
    "continue": "CONTINUE",
    "True": "TRUE",
    "False": "FALSE",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
    "input": "INPUT",
    "type": "TYPE",
    "func": "FUNC",
    "return": "RETURN",
    "number": "NUMBER_TYPE",
    "string": "STRING_TYPE",
    "boolean": "BOOLEAN_TYPE",
    "use": "USE",
}


class LexerError(Exception):
    def __init__(self, message, line, column):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(message)


class Lexer:
    def __init__(self, code):
        self.code = code
        self.tokens = []

        self.line = 1
        self.column = 1

        self.indent_stack = [0]
        self.brace_depth = 0

    # =========================================================
    # Tokenization
    # =========================================================

    def tokenize(self):
        lines = self.code.splitlines()

        for line_number, raw_line in enumerate(lines, start=1):
            self.line = line_number

            if not raw_line.strip():
                continue

            line = self._remove_comment(raw_line)

            if not line.strip():
                continue

            indentation = self._get_indentation(line)
            leading = len(line) - len(line.lstrip(" \t"))

            if self.brace_depth == 0:
                self._handle_indentation(indentation)

            self._tokenize_line(line, leading)

            self.tokens.append(
                Token(
                    "NEWLINE",
                    None,
                    self.line,
                    len(line) + 1,
                )
            )

        if self.brace_depth != 0:
            raise LexerError(
                "Unclosed dictionary brace",
                self.line,
                1,
            )

        while len(self.indent_stack) > 1:
            self.indent_stack.pop()

            self.tokens.append(
                Token(
                    "DEDENT",
                    None,
                    self.line,
                    1,
                )
            )

        self.tokens.append(
            Token(
                "EOF",
                None,
                self.line + 1,
                1,
            )
        )

        return self.tokens

    # =========================================================
    # Indentation
    # =========================================================

    def _get_indentation(self, line):
        count = 0

        for char in line:
            if char == " ":
                count += 1

            elif char == "\t":
                count += 4

            else:
                break

        return count

    def _handle_indentation(self, indentation):
        current = self.indent_stack[-1]

        if indentation > current:
            self.indent_stack.append(indentation)

            self.tokens.append(
                Token(
                    "INDENT",
                    indentation,
                    self.line,
                    1,
                )
            )

            return

        if indentation < current:
            while (
                len(self.indent_stack) > 1
                and indentation < self.indent_stack[-1]
            ):
                self.indent_stack.pop()

                self.tokens.append(
                    Token(
                        "DEDENT",
                        None,
                        self.line,
                        1,
                    )
                )

            if indentation != self.indent_stack[-1]:
                raise LexerError(
                    "Invalid indentation",
                    self.line,
                    1,
                )

    # =========================================================
    # Comments
    # =========================================================

    def _remove_comment(self, line):
        result = []

        quote = None
        escaped = False

        for char in line:
            if escaped:
                result.append(char)
                escaped = False
                continue

            if char == "\\":
                result.append(char)
                escaped = True
                continue

            if char in ("'", '"'):
                if quote is None:
                    quote = char

                elif quote == char:
                    quote = None

                result.append(char)
                continue

            if char == "#" and quote is None:
                break

            result.append(char)

        return "".join(result)

    # =========================================================
    # Number reader
    # =========================================================

    def _read_number(self, line, start):
        i = start

        while i < len(line) and line[i].isdigit():
            i += 1

        is_float = False

        # Decimal part.
        # A dot is part of a number only when followed by a digit.
        if (
            i + 1 < len(line)
            and line[i] == "."
            and line[i + 1].isdigit()
        ):
            is_float = True
            i += 1

            while i < len(line) and line[i].isdigit():
                i += 1

        # Scientific notation: 1e3, 2.5e-4
        if i < len(line) and line[i] in ("e", "E"):
            exponent_start = i
            j = i + 1

            if j < len(line) and line[j] in ("+", "-"):
                j += 1

            digit_start = j

            while j < len(line) and line[j].isdigit():
                j += 1

            if j > digit_start:
                is_float = True
                i = j

            else:
                i = exponent_start

        text = line[start:i]

        try:
            value = float(text) if is_float else int(text)
        except ValueError:
            raise LexerError(
                f"Invalid number: {text}",
                self.line,
                start + 1,
            ) from None

        self.tokens.append(
            Token(
                "NUMBER",
                value,
                self.line,
                start + 1,
            )
        )

        return i

    # =========================================================
    # Line tokenizer
    # =========================================================

    def _tokenize_line(self, line, start_index=0):
        i = start_index

        punctuation = {
            ":": "COLON",
            "(": "LPAREN",
            ")": "RPAREN",
            "[": "LBRACKET",
            "]": "RBRACKET",
            ",": "COMMA",
            "{": "LBRACE",
            "}": "RBRACE",
            ".": "DOT",
        }

        while i < len(line):
            char = line[i]

            if char.isspace():
                i += 1
                continue

            # Numbers
            if char.isdigit():
                i = self._read_number(line, i)
                continue

            # Strings
            if char in ("'", '"'):
                i = self._read_string(line, i)
                continue

            # Identifiers / keywords
            if char.isalpha() or char == "_":
                start = i

                while i < len(line):
                    current = line[i]

                    if current.isalnum() or current == "_":
                        i += 1
                    else:
                        break

                value = line[start:i]

                token_type = KEYWORDS.get(
                    value,
                    "IDENTIFIER",
                )

                self.tokens.append(
                    Token(
                        token_type,
                        value,
                        self.line,
                        start + 1,
                    )
                )

                continue

            # Two-character operators
            if i + 1 < len(line):
                operator = line[i:i + 2]

                if operator in {
                    "==",
                    "!=",
                    "<=",
                    ">=",
                }:
                    self.tokens.append(
                        Token(
                            "OPERATOR",
                            operator,
                            self.line,
                            i + 1,
                        )
                    )

                    i += 2
                    continue

            # One-character operators
            if char in {
                "=",
                "+",
                "-",
                "*",
                "/",
                "%",
                "<",
                ">",
            }:
                self.tokens.append(
                    Token(
                        "OPERATOR",
                        char,
                        self.line,
                        i + 1,
                    )
                )

                i += 1
                continue

            # Punctuation
            if char in punctuation:
                self.tokens.append(
                    Token(
                        punctuation[char],
                        char,
                        self.line,
                        i + 1,
                    )
                )

                if char == "{":
                    self.brace_depth += 1

                elif char == "}":
                    self.brace_depth -= 1

                    if self.brace_depth < 0:
                        raise LexerError(
                            "Unexpected closing brace",
                            self.line,
                            i + 1,
                        )

                i += 1
                continue

            raise LexerError(
                f"Unexpected character {char!r}",
                self.line,
                i + 1,
            )

    # =========================================================
    # String reader
    # =========================================================

    def _read_string(self, line, start):
        quote = line[start]

        i = start + 1
        value = []

        escapes = {
            "n": "\n",
            "t": "\t",
            "r": "\r",
            "\\": "\\",
            "'": "'",
            '"': '"',
        }

        while i < len(line):
            char = line[i]

            if char == quote:
                self.tokens.append(
                    Token(
                        "STRING",
                        "".join(value),
                        self.line,
                        start + 1,
                    )
                )

                return i + 1

            if char == "\\":
                i += 1

                if i >= len(line):
                    raise LexerError(
                        "Unterminated string",
                        self.line,
                        start + 1,
                    )

                escaped_char = line[i]

                value.append(
                    escapes.get(
                        escaped_char,
                        escaped_char,
                    )
                )

                i += 1
                continue

            value.append(char)
            i += 1

        raise LexerError(
            "Unterminated string",
            self.line,
            start + 1,
        )


# =============================================================
# Public API
# =============================================================

def tokenize(code):
    return Lexer(code).tokenize()

from __future__ import annotations

from dataclasses import dataclass

from formula import Formula, Kind


@dataclass
class Parser:
    text: str
    pos: int = 0

    def parse(self) -> Formula:
        node = self.parse_temporal_level()
        self.skip_ws()
        if self.pos != len(self.text):
            raise ValueError(f"unexpected token at position {self.pos}: '{self.text[self.pos:]}'")
        return node

    # Directive precedence: ¬ > ∧ > ∨ > ⇒ > temporal
    def parse_temporal_level(self) -> Formula:
        self.skip_ws()

        for keyword, kind in (("EX", Kind.EX), ("AX", Kind.AX), ("EF", Kind.EF), ("AF", Kind.AF), ("EG", Kind.EG), ("AG", Kind.AG)):
            if self.match_keyword(keyword):
                inner = self.parse_temporal_level()
                return Formula(kind, left=inner)

        if self.match_literal("E["):
            left = self.parse_temporal_level()
            self.expect_u()
            right = self.parse_temporal_level()
            self.expect("]")
            return Formula(Kind.EU, left=left, right=right)

        if self.match_literal("A["):
            left = self.parse_temporal_level()
            self.expect_u()
            right = self.parse_temporal_level()
            self.expect("]")
            return Formula(Kind.AU, left=left, right=right)

        return self.parse_implies()

    def parse_implies(self) -> Formula:
        left = self.parse_or()
        self.skip_ws()
        if self.match_literal("=>") or self.match_literal("⇒"):
            right = self.parse_implies()
            return Formula(Kind.IMPLIES, left=left, right=right)
        return left

    def parse_or(self) -> Formula:
        left = self.parse_and()
        while True:
            self.skip_ws()
            if self.match_literal("|") or self.match_literal("∨"):
                right = self.parse_and()
                left = Formula(Kind.OR, left=left, right=right)
            else:
                return left

    def parse_and(self) -> Formula:
        left = self.parse_not()
        while True:
            self.skip_ws()
            if self.match_literal("&") or self.match_literal("∧"):
                right = self.parse_not()
                left = Formula(Kind.AND, left=left, right=right)
            else:
                return left

    def parse_not(self) -> Formula:
        self.skip_ws()
        if self.match_literal("!") or self.match_literal("¬"):
            return Formula(Kind.NOT, left=self.parse_not())
        return self.parse_primary()

    def parse_primary(self) -> Formula:
        self.skip_ws()
        if self.match_literal("("):
            node = self.parse_temporal_level()
            self.expect(")")
            return node
        if self.match_keyword("true"):
            return Formula(Kind.TRUE)
        if self.match_keyword("false"):
            return Formula(Kind.FALSE)

        ident = self.parse_ident()
        if ident is None:
            raise ValueError(f"expected atom or '(' at position {self.pos}")
        return Formula(Kind.ATOM, atom=ident)

    def parse_ident(self) -> str | None:
        self.skip_ws()
        if self.pos >= len(self.text):
            return None
        ch = self.text[self.pos]
        if not (ch.isalpha() or ch == "_"):
            return None
        start = self.pos
        self.pos += 1
        while self.pos < len(self.text) and (self.text[self.pos].isalnum() or self.text[self.pos] == "_"):
            self.pos += 1
        return self.text[start:self.pos]

    def expect_u(self) -> None:
        self.skip_ws()
        if self.match_keyword("U") or self.match_literal("U"):
            return
        raise ValueError(f"expected U at position {self.pos}")

    def expect(self, literal: str) -> None:
        if not self.match_literal(literal):
            raise ValueError(f"expected '{literal}' at position {self.pos}")

    def skip_ws(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.pos += 1

    def match_keyword(self, keyword: str) -> bool:
        self.skip_ws()
        end = self.pos + len(keyword)
        if self.text[self.pos:end] != keyword:
            return False
        if end < len(self.text) and (self.text[end].isalnum() or self.text[end] == "_"):
            return False
        self.pos = end
        return True

    def match_literal(self, literal: str) -> bool:
        self.skip_ws()
        end = self.pos + len(literal)
        if self.text[self.pos:end] == literal:
            self.pos = end
            return True
        return False


def parse_formula(text: str) -> Formula:
    return Parser(text).parse()

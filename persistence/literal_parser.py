class _LiteralParser:
    def __init__(self, source):
        self.source = source
        self.index = 0

    def parse(self):
        value = self._value()
        self._space()
        if self.index != len(self.source):
            raise ValueError("Unexpected data")
        return value

    def _space(self):
        while (self.index < len(self.source)
               and self.source[self.index].isspace()):
            self.index += 1

    def _value(self):
        self._space()
        if self.index >= len(self.source):
            raise ValueError("Expected value")
        char = self.source[self.index]
        if char in ("'", '"'):
            return self._string()
        if char == "(":
            values, comma = self._sequence(")")
            if not values or comma:
                return tuple(values)
            return values[0]
        if char == "[":
            values, _ = self._sequence("]")
            return values
        if char == "{":
            return self._mapping()
        if char.isdigit() or char in "+-.":
            return self._number()
        for word, value in (("True", True), ("False", False),
                            ("None", None)):
            end = self.index + len(word)
            if (self.source.startswith(word, self.index)
                    and (end == len(self.source)
                         or not (self.source[end].isalnum()
                                 or self.source[end] == "_"))):
                self.index = end
                return value
        raise ValueError("Unsupported literal")

    def _sequence(self, closing):
        self.index += 1
        values = []
        comma = False
        self._space()
        if self._consume(closing):
            return values, comma
        while True:
            values.append(self._value())
            self._space()
            if self._consume(closing):
                return values, comma
            if not self._consume(","):
                raise ValueError("Expected comma")
            comma = True
            self._space()
            if self._consume(closing):
                return values, comma

    def _mapping(self):
        self.index += 1
        result = {}
        self._space()
        if self._consume("}"):
            return result
        while True:
            key = self._value()
            self._space()
            if not self._consume(":"):
                raise ValueError("Expected colon")
            result[key] = self._value()
            self._space()
            if self._consume("}"):
                return result
            if not self._consume(","):
                raise ValueError("Expected comma")
            self._space()
            if self._consume("}"):
                return result

    def _string(self):
        quote = self.source[self.index]
        self.index += 1
        chars = []
        while self.index < len(self.source):
            char = self.source[self.index]
            self.index += 1
            if char == quote:
                return "".join(chars)
            if char != "\\":
                chars.append(char)
                continue
            if self.index >= len(self.source):
                raise ValueError("Unfinished escape")
            escaped = self.source[self.index]
            self.index += 1
            replacements = {
                "\\": "\\", "'": "'", '"': '"', "a": "\a",
                "b": "\b", "f": "\f", "n": "\n", "r": "\r",
                "t": "\t", "v": "\v",
            }
            if escaped in replacements:
                chars.append(replacements[escaped])
            elif escaped in ("x", "u", "U"):
                width = {"x": 2, "u": 4, "U": 8}[escaped]
                chars.append(self._unicode_escape(width))
            elif escaped in "01234567":
                digits = escaped
                while (len(digits) < 3 and self.index < len(self.source)
                       and self.source[self.index] in "01234567"):
                    digits += self.source[self.index]
                    self.index += 1
                chars.append(chr(int(digits, 8)))
            else:
                raise ValueError("Unsupported escape")
        raise ValueError("Unclosed string")

    def _unicode_escape(self, width):
        digits = self.source[self.index:self.index + width]
        if len(digits) != width:
            raise ValueError("Incomplete escape")
        try:
            value = int(digits, 16)
            char = chr(value)
        except ValueError:
            raise ValueError("Invalid escape")
        self.index += width
        return char

    def _number(self):
        start = self.index
        if self.source[self.index] in "+-":
            self.index += 1
        digits = 0
        while self.index < len(self.source) and self.source[self.index].isdigit():
            digits += 1
            self.index += 1
        floating = False
        if self.index < len(self.source) and self.source[self.index] == ".":
            floating = True
            self.index += 1
            while self.index < len(self.source) and self.source[self.index].isdigit():
                digits += 1
                self.index += 1
        if self.index < len(self.source) and self.source[self.index] in "eE":
            floating = True
            self.index += 1
            if self.index < len(self.source) and self.source[self.index] in "+-":
                self.index += 1
            exponent_start = self.index
            while self.index < len(self.source) and self.source[self.index].isdigit():
                self.index += 1
            if exponent_start == self.index:
                raise ValueError("Invalid exponent")
        if digits == 0:
            raise ValueError("Invalid number")
        token = self.source[start:self.index]
        try:
            return float(token) if floating else int(token)
        except ValueError:
            raise ValueError("Invalid number")

    def _consume(self, token):
        if self.source.startswith(token, self.index):
            self.index += len(token)
            return True
        return False


def literal_eval(source):
    if not isinstance(source, str):
        raise ValueError("Expected text")
    return _LiteralParser(source).parse()

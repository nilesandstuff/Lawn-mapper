"""Which Python files of the live update (S4 runs Python 3.11) would only parse on 3.12 or later: a string inside an f-string's braces that uses the f-string's own quotes, a backslash or a comment in there.
  python3 tools/py311.py <file> ..    names each place and fails when there is one. On 3.11 or older the parser itself says it; on 3.12 and later the tokens are read"""
import ast
import io
import sys
import tokenize


def faults(src):
    if sys.version_info < (3, 12):
        try:
            ast.parse(src); return []
        except SyntaxError as e:
            return [(e.lineno, e.msg)]
    ast.parse(src); out, stack = [], []; quote = lambda s: s.lstrip("rRbBuUfF")  # noqa: E731
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type == tokenize.FSTRING_START:
            q = quote(t.string)
            if stack and q[0] == stack[-1][0] and len(q) >= len(stack[-1]):
                out.append((t.start[0], "an f-string in an f-string of the same quotes"))
            if any(len(s) == 1 and q[0] == s for s in stack[:-1]):
                out.append((t.start[0], "an f-string in an f-string of the same quotes"))
            stack.append(q)
        elif t.type == tokenize.FSTRING_END:
            stack.pop()
        elif stack and t.type == tokenize.STRING:
            s = quote(t.string)
            if any(q[0] in s if len(q) == 1 else q in s for q in stack):
                out.append((t.start[0], "a string in an f-string's braces with its own quotes"))
            if "\\" in s:
                out.append((t.start[0], "a backslash in an f-string's braces"))
        elif stack and t.type == tokenize.COMMENT:
            out.append((t.start[0], "a comment in an f-string's braces"))
        elif len(stack) and t.type in (tokenize.NL, tokenize.NEWLINE) and len(stack[-1]) == 1:
            out.append((t.start[0], "an f-string's braces over two lines"))
    return out


if __name__ == "__main__":
    bad = [(f, n, w) for f in sys.argv[1:] for n, w in faults(open(f, encoding="utf-8").read())]
    for f, n, w in bad:
        print(f"{f}:{n}: {w}")
    sys.exit(1 if bad else 0)

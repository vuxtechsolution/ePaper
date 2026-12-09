"""Minimal S-expression reader/writer for KiCad files."""
import re

_TOKEN = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)', re.S)


class Sym(str):
    """An unquoted atom (keyword or number)."""


def parse(text):
    stack, cur = [], []
    for m in _TOKEN.finditer(text):
        tok = m.group(1)
        if tok == "(":
            stack.append(cur)
            cur = []
        elif tok == ")":
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif tok.startswith('"'):
            cur.append(tok[1:-1].replace('\\"', '"').replace("\\\\", "\\"))
        else:
            cur.append(Sym(tok))
    return cur[0]


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def dump(node, indent=0):
    if isinstance(node, list) and node and isinstance(node[0], str):
        node = [Sym(node[0])] + node[1:]
    if not isinstance(node, list):
        if isinstance(node, Sym):
            return str(node)
        if isinstance(node, (int, float)):
            return fmt(node)
        return q(node)
    if all(not isinstance(c, list) for c in node) or len(node) <= 2 and not any(isinstance(c, list) and len(c) > 3 for c in node):
        return "(" + " ".join(dump(c) for c in node) + ")"
    pad = "  " * (indent + 1)
    head = [node[0]]
    i = 1
    while i < len(node) and not isinstance(node[i], list):
        head.append(node[i])
        i += 1
    out = "(" + " ".join(dump(c) for c in head)
    for c in node[i:]:
        out += "\n" + pad + dump(c, indent + 1)
    return out + ")"


def fmt(v):
    if isinstance(v, int):
        return str(v)
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def find(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return None


def find_all(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]

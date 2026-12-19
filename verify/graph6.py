"""Strict, self-contained graph6 codec for the verifier.

Independent of ``search/`` by design (project rule 4). Format reference:
B. McKay, "Description of graph6, sparse6 and digraph6 encodings"
(https://users.cecs.anu.edu.au/~bdm/data/formats.txt).

Only checked against ``networkx`` in the tests, never used together at runtime.
"""

from __future__ import annotations

HEADER = ">>graph6<<"
_MIN, _MAX = 63, 126


class Graph6Error(ValueError):
    pass


def _check_chars(data: str) -> None:
    for ch in data:
        if not _MIN <= ord(ch) <= _MAX:
            raise Graph6Error(f"invalid graph6 character {ch!r}")


def _decode_n(data: str) -> tuple[int, int]:
    """Return (n, number of characters consumed)."""
    if not data:
        raise Graph6Error("empty graph6 string")
    if data[0] != "~":
        return ord(data[0]) - 63, 1
    if len(data) >= 2 and data[1] == "~":
        if len(data) < 8:
            raise Graph6Error("truncated 8-byte vertex count")
        n = 0
        for ch in data[2:8]:
            n = (n << 6) | (ord(ch) - 63)
        if n <= 258047:
            raise Graph6Error("non-canonical vertex count encoding")
        return n, 8
    if len(data) < 4:
        raise Graph6Error("truncated 4-byte vertex count")
    n = 0
    for ch in data[1:4]:
        n = (n << 6) | (ord(ch) - 63)
    if n <= 62:
        raise Graph6Error("non-canonical vertex count encoding")
    return n, 4


def decode(line: str) -> tuple[int, list[tuple[int, int]]]:
    """Decode one graph6 line into ``(n, edges)`` with edges ``(i, j)``, ``i < j``."""
    s = line.strip()
    if s.startswith(HEADER):
        s = s[len(HEADER):]
    if s.startswith(":") or s.startswith(";"):
        raise Graph6Error("sparse6 is not supported")
    if s.startswith("&"):
        raise Graph6Error("digraph6 is not supported")
    _check_chars(s)
    n, k = _decode_n(s)
    body = s[k:]
    nbits = n * (n - 1) // 2
    need = (nbits + 5) // 6
    if len(body) != need:
        raise Graph6Error(f"expected {need} data characters for n={n}, got {len(body)}")
    bits: list[int] = []
    for ch in body:
        v = ord(ch) - 63
        bits.extend((v >> (5 - t)) & 1 for t in range(6))
    if any(bits[nbits:]):
        raise Graph6Error("non-zero padding bits")
    edges: list[tuple[int, int]] = []
    pos = 0
    for j in range(1, n):
        for i in range(j):
            if bits[pos]:
                edges.append((i, j))
            pos += 1
    return n, edges


def encode(n: int, edges) -> str:
    """Encode ``(n, edges)`` as graph6 (no header). Edges may be in any orientation."""
    if n < 0 or n > 68719476735:
        raise Graph6Error(f"n out of range: {n}")
    adj = set()
    for u, v in edges:
        if u == v:
            raise Graph6Error("loops are not representable in graph6")
        if not (0 <= u < n and 0 <= v < n):
            raise Graph6Error(f"edge ({u}, {v}) out of range for n={n}")
        adj.add((min(u, v), max(u, v)))
    if n <= 62:
        head = chr(63 + n)
    elif n <= 258047:
        head = "~" + "".join(chr(63 + ((n >> s) & 63)) for s in (12, 6, 0))
    else:
        head = "~~" + "".join(chr(63 + ((n >> s) & 63)) for s in (30, 24, 18, 12, 6, 0))
    bits = [1 if (i, j) in adj else 0 for j in range(1, n) for i in range(j)]
    bits.extend([0] * (-len(bits) % 6))
    body = "".join(
        chr(63 + sum(bits[k + t] << (5 - t) for t in range(6))) for k in range(0, len(bits), 6)
    )
    return head + body

"""Minimal immutable simple graph with exact (integer) structural queries."""

from __future__ import annotations

import hashlib
from collections import deque
from dataclasses import dataclass
from functools import cached_property

from verify import graph6


@dataclass(frozen=True)
class Graph:
    n: int
    edges: tuple[tuple[int, int], ...]  # normalised: i < j, sorted, no duplicates

    @classmethod
    def from_edges(cls, n: int, edges) -> "Graph":
        norm = set()
        for u, v in edges:
            if u == v:
                raise ValueError("loops are not allowed")
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError(f"edge ({u}, {v}) out of range for n={n}")
            norm.add((min(u, v), max(u, v)))
        return cls(n, tuple(sorted(norm)))

    @classmethod
    def from_graph6(cls, line: str) -> "Graph":
        n, edges = graph6.decode(line)
        return cls.from_edges(n, edges)

    def to_graph6(self) -> str:
        return graph6.encode(self.n, self.edges)

    @property
    def m(self) -> int:
        return len(self.edges)

    def digest(self) -> str:
        """Label-dependent identifier: sha256 of the graph6 string, truncated."""
        return hashlib.sha256(self.to_graph6().encode("ascii")).hexdigest()[:16]

    @cached_property
    def neighbours(self) -> tuple[frozenset[int], ...]:
        nb: list[set[int]] = [set() for _ in range(self.n)]
        for u, v in self.edges:
            nb[u].add(v)
            nb[v].add(u)
        return tuple(frozenset(s) for s in nb)

    @cached_property
    def degrees(self) -> tuple[int, ...]:
        return tuple(len(s) for s in self.neighbours)

    @cached_property
    def distances(self) -> tuple[tuple[int | None, ...], ...]:
        """All-pairs shortest-path lengths by BFS; ``None`` for unreachable pairs."""
        rows = []
        for s in range(self.n):
            dist: list[int | None] = [None] * self.n
            dist[s] = 0
            queue = deque([s])
            while queue:
                u = queue.popleft()
                for w in self.neighbours[u]:
                    if dist[w] is None:
                        dist[w] = dist[u] + 1
                        queue.append(w)
            rows.append(tuple(dist))
        return tuple(rows)

    def is_connected(self) -> bool:
        if self.n == 0:
            return False
        return all(d is not None for d in self.distances[0])

    def is_tree(self) -> bool:
        return self.n >= 1 and self.m == self.n - 1 and self.is_connected()

    # -- exact integer matrices --------------------------------------------- #

    def adjacency_matrix(self) -> list[list[int]]:
        a = [[0] * self.n for _ in range(self.n)]
        for u, v in self.edges:
            a[u][v] = a[v][u] = 1
        return a

    def laplacian_matrix(self) -> list[list[int]]:
        lap = [[0] * self.n for _ in range(self.n)]
        for u, v in self.edges:
            lap[u][v] = lap[v][u] = -1
        for v, d in enumerate(self.degrees):
            lap[v][v] = d
        return lap


def path_graph(n: int) -> Graph:
    return Graph.from_edges(n, [(i, i + 1) for i in range(n - 1)])

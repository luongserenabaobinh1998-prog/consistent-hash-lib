"""consistent_hash_lib — a consistent-hashing ring with virtual nodes.

Consistent hashing maps both keys and nodes onto the same circular hash space.
A key is served by the first node clockwise from it. When a node joins or leaves,
only the keys in its arc move — roughly 1/N of them — instead of almost every key
being remapped (as happens with plain `hash(key) % N`). That property is what lets
caches, shards and DHTs (Cassandra, memcached clients, IPFS) scale without a
storm of misses on every membership change.

Each physical node is placed at many points on the ring (`replicas`) so load
stays even even with a handful of nodes.
"""
from __future__ import annotations

import bisect
import hashlib
from typing import Iterable


def _hash(key: str) -> int:
    return int.from_bytes(hashlib.md5(key.encode("utf-8")).digest()[:8], "big")


class HashRing:
    def __init__(self, nodes: Iterable[str] | None = None, replicas: int = 100) -> None:
        if replicas < 1:
            raise ValueError("replicas must be >= 1")
        self.replicas = replicas
        self._ring: dict[int, str] = {}
        self._sorted: list[int] = []
        self._nodes: set[str] = set()
        for n in nodes or []:
            self.add_node(n)

    @property
    def nodes(self) -> set[str]:
        return set(self._nodes)

    def add_node(self, node: str) -> None:
        if node in self._nodes:
            return
        self._nodes.add(node)
        for i in range(self.replicas):
            h = _hash(f"{node}#{i}")
            self._ring[h] = node
            bisect.insort(self._sorted, h)

    def remove_node(self, node: str) -> None:
        if node not in self._nodes:
            raise KeyError(node)
        self._nodes.discard(node)
        for i in range(self.replicas):
            h = _hash(f"{node}#{i}")
            del self._ring[h]
            self._sorted.pop(bisect.bisect_left(self._sorted, h))

    def get_node(self, key: str) -> str | None:
        """Node responsible for `key` (first node clockwise). None if ring empty."""
        if not self._sorted:
            return None
        idx = bisect.bisect(self._sorted, _hash(key))
        if idx == len(self._sorted):
            idx = 0
        return self._ring[self._sorted[idx]]

    def get_nodes(self, key: str, count: int) -> list[str]:
        """Up to `count` distinct nodes clockwise from `key` (for replication)."""
        if not self._sorted or count <= 0:
            return []
        out: list[str] = []
        idx = bisect.bisect(self._sorted, _hash(key))
        for _ in range(len(self._sorted)):
            node = self._ring[self._sorted[idx % len(self._sorted)]]
            if node not in out:
                out.append(node)
                if len(out) == count:
                    break
            idx += 1
        return out

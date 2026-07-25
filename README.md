# consistent-hash-lib

A consistent-hash-libing ring with virtual nodes — pure Python, stdlib only.

`hash(key) % N` looks fine until `N` changes: add or drop one node and almost
every key moves, so every cache misses and every shard reshuffles at once.
Consistent hashing places keys and nodes on the same circle and serves each key
from the next node clockwise, so a membership change only moves the keys in that
node's arc — about **1/N** of them. It is the routing layer behind Cassandra,
memcached clients, CDNs and DHTs.

Each node is placed at many points on the ring (`replicas`) so load stays even
with only a few nodes.

## Usage

```python
from consistent_hash_lib import HashRing

ring = HashRing(["cache-a", "cache-b", "cache-c"], replicas=150)
ring.get_node("user:42")          # -> the node that owns this key
ring.get_nodes("user:42", 2)      # -> 2 distinct nodes, for replication

ring.add_node("cache-d")          # only ~1/4 of keys remap, not all of them
ring.remove_node("cache-a")
```

## API

| Method | Description |
|---|---|
| `HashRing(nodes=None, replicas=100)` | Build a ring; `replicas` = virtual points per node. |
| `add_node(node)` / `remove_node(node)` | Grow or shrink the cluster. |
| `get_node(key) -> str \| None` | Node that owns `key` (first clockwise). |
| `get_nodes(key, count) -> list[str]` | Up to `count` distinct nodes for replication. |
| `nodes -> set[str]` | Current members. |

## Tests

```bash
python -m pytest -q
```

The suite checks that adding a node remaps far fewer keys than a modulo scheme
and that virtual nodes keep load within a tight spread.

## License

MIT

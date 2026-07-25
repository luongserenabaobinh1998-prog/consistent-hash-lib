import pytest

from consistent_hash_lib import HashRing


def test_empty_ring_returns_none():
    assert HashRing().get_node("anything") is None


def test_key_maps_to_a_member_node():
    ring = HashRing(["a", "b", "c"])
    assert ring.get_node("user:42") in {"a", "b", "c"}


def test_lookup_is_deterministic():
    ring = HashRing(["a", "b", "c"])
    assert ring.get_node("k") == ring.get_node("k")


def test_minimal_remap_on_node_add():
    keys = [f"key-{i}" for i in range(2000)]
    ring = HashRing(["n1", "n2", "n3", "n4"])
    before = {k: ring.get_node(k) for k in keys}
    ring.add_node("n5")
    moved = sum(1 for k in keys if ring.get_node(k) != before[k])
    # Only keys in the new node's arc should move: far below the 4/5 that a
    # modulo scheme would reshuffle. Allow generous slack for hash variance.
    assert moved < len(keys) * 0.45


def test_removed_node_never_returned():
    ring = HashRing(["a", "b", "c"])
    ring.remove_node("b")
    assert ring.nodes == {"a", "c"}
    assert all(ring.get_node(f"k{i}") in {"a", "c"} for i in range(500))


def test_load_is_roughly_balanced():
    ring = HashRing(["a", "b", "c", "d"], replicas=200)
    counts = {n: 0 for n in ring.nodes}
    for i in range(8000):
        counts[ring.get_node(f"k{i}")] += 1
    lo, hi = min(counts.values()), max(counts.values())
    assert hi < lo * 1.6  # within ~60% spread thanks to virtual nodes


def test_get_nodes_returns_distinct_for_replication():
    ring = HashRing(["a", "b", "c", "d"])
    picks = ring.get_nodes("key", 3)
    assert len(picks) == 3 and len(set(picks)) == 3


def test_add_is_idempotent_and_remove_unknown_raises():
    ring = HashRing(["a"])
    ring.add_node("a")
    assert ring.nodes == {"a"}
    with pytest.raises(KeyError):
        ring.remove_node("zzz")


def test_replicas_must_be_positive():
    with pytest.raises(ValueError):
        HashRing(replicas=0)

"""Show that adding a node only remaps a small slice of keys."""
from consistent_hash_lib import HashRing

keys = [f"key-{i}" for i in range(10_000)]
ring = HashRing(["n1", "n2", "n3", "n4"], replicas=150)

before = {k: ring.get_node(k) for k in keys}
ring.add_node("n5")
moved = sum(1 for k in keys if ring.get_node(k) != before[k])

print(f"nodes now       : {sorted(ring.nodes)}")
print(f"keys remapped   : {moved}/{len(keys)} ({moved / len(keys):.1%})")
print(f"modulo would be : ~{len(keys) * 4 // 5}/{len(keys)} (80%)")
print(f"owner of 'user:42' : {ring.get_node('user:42')}")
print(f"replicas for it    : {ring.get_nodes('user:42', 3)}")

"""Test cases for memory_tracker.py"""
from memory_tracker import MemoryTracker, track_memory
import gc


# Test 1: Large Allocation
print("=== Test 1: Large Allocation (100MB list) ===")
with MemoryTracker():
    big_list = [0] * 5_000_000
    for i in range(len(big_list)):
        big_list[i] = i + 1
print()


# Test 2: Decorator - Transient Allocation
print("=== Test 2: Decorator (allocates and frees) ===")
@track_memory
def transient_allocation():
    data = [i ** 2 for i in range(1_000_000)]
    return len(data)

result = transient_allocation()
print(f"Function returned: {result}")
print()


# Test 3: Collectable Circular Reference
print("=== Test 3: Collectable Circular Reference ===")
class NodeA:
    def __init__(self, val):
        self.val = val
        self.next = None
    def __del__(self):
        pass

class NodeB:
    def __init__(self, val):
        self.val = val
        self.next = None

@track_memory
def collectable_cycle():
    for _ in range(1000):
        a = NodeA(1)
        b = NodeB(2)
        a.next = b
        b.next = a
    del a, b
    gc.collect()

collectable_cycle()
print()


# Test 4: Uncollectable Circular Reference (Object Resurrection)
print("=== Test 4: Uncollectable Cycle (Resurrection) ===")
leaked_objects = []

class LeakyNode:
    def __init__(self, val):
        self.val = val
        self.next = None
    def __del__(self):
        leaked_objects.append(self)

@track_memory
def uncollectable_cycle():
    for _ in range(1000):
        a = LeakyNode(1)
        b = LeakyNode(2)
        a.next = b
        b.next = a
    del a, b
    gc.collect()

uncollectable_cycle()
print(f"Resurrected objects: {len(leaked_objects)}")
print()


# Test 5: Deep Object Sizing
print("=== Test 5: Deep Object Sizing (manual) ===")
with MemoryTracker() as tracker:
    nested = [[list(range(100)) for _ in range(10)] for _ in range(10)]
    shallow = __import__('sys').getsizeof(nested)
    deep = tracker.total_obj_memory(nested)
    print(f"Shallow size: {shallow} bytes")
    print(f"Deep size:    {deep} bytes ({deep / (1024**2):.4f}MB)")
    print(f"Ratio:        {deep / shallow:.1f}x")

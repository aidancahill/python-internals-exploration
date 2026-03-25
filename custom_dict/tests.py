import sys
import time


"""Test cases for custom_dict.py"""
print("-" * 50)
print("BASIC OPERATIONS")
print("-" * 50)

my_dict = CustomDictionary()

# Test 1: Set 100 keys
print("=== Test 1: Set 100 Keys ===")
for i in range(100):
    my_dict[f"key_{i}"] = f"value_{i}"
print(f"After inserting 100 keys: len = {len(my_dict)}")

for i in range(100):
    assert my_dict[f"key_{i}"] == f"value_{i}", f"Failed to get key_{i}"
print("All 100 keys retrieved correctly")

for i in range(50):
    del my_dict[f"key_{i}"]
print(f"After deleting 50 keys: len = {len(my_dict)}")

for i in range(50):
    assert f"key_{i}" not in my_dict, f"key_{i} should be deleted"
print("All 50 deleted keys confirmed missing")

for i in range(50, 100):
    assert my_dict[f"key_{i}"] == f"value_{i}", f"Failed to get key_{i}"
print("All 50 remaining keys still accessible")

# Test 2: Test key update
print("=== Test 2: Test Key Update ===")
my_dict["key_50"] = "updated_value"
assert my_dict["key_50"] == "updated_value"
print("Key update works correctly")

# Test 3: Test KeyError
print("=== Test 3: Test KeyError ===")
try:
    my_dict["nonexistent"]
    assert False, "Should have raised KeyError"
except KeyError:
    print("KeyError raised correctly for missing key")

# Test 4: Test Edge cases
print("=== Test 4: Test Edge cases ===")
empty = CustomDictionary()
assert len(empty) == 0
assert "anything" not in empty
print("Empty dict edge cases pass")

# Test 5: Benchmark CustomDictionary vs built-in
print("=== Test 4: Benchmark CustomDictionary vs built-in ===")

N = 10_000

start = time.perf_counter()
cd = CustomDictionary()
for i in range(N):
    cd[f"k{i}"] = i
custom_time = time.perf_counter() - start

start = time.perf_counter()
pd = {}
for i in range(N):
    pd[f"k{i}"] = i
builtin_time = time.perf_counter() - start

print(f"Custom dict:  {custom_time:.4f}s for {N} inserts")
print(f"Built-in dict: {builtin_time:.6f}s for {N} inserts")
print(f"Built-in is ~{custom_time / builtin_time:.0f}x faster")
print(f"\nShallow Memory (sys.getsizeof only):")
print(f"  Custom backing list: {sys.getsizeof(cd.pairs)} bytes")
print(f"  Built-in dict:      {sys.getsizeof(pd)} bytes")

def deep_getsizeof(obj, seen=None):
    """Recursively measure total memory of an object and everything it references."""
    if seen is None:
        seen = set()
 
    obj_id = id(obj)
    if obj_id in seen:
        return 0
    seen.add(obj_id)
 
    size = sys.getsizeof(obj)
 
    if isinstance(obj, dict):
        for k, v in obj.items():
            size += deep_getsizeof(k, seen)
            size += deep_getsizeof(v, seen)
    elif isinstance(obj, (list, tuple, set, frozenset)):
        for item in obj:
            size += deep_getsizeof(item, seen)
    elif isinstance(obj, CustomDictionary):
        size += deep_getsizeof(obj.pairs, seen)
    elif isinstance(obj, DictPair):
        size += deep_getsizeof(obj.key, seen)
        size += deep_getsizeof(obj.value, seen)
 
    return size

custom_deep = deep_getsizeof(cd)
builtin_deep = deep_getsizeof(pd)

print(f"\nDeep Memory (recursive, following all references):")
print(f"  Custom dict total:  {custom_deep:,} bytes ({custom_deep / 1024:.1f} KB)")
print(f"  Built-in dict total: {builtin_deep:,} bytes ({builtin_deep / 1024:.1f} KB)")
print(f"  Ratio: Custom is {custom_deep / builtin_deep:.2f}x the size of built-in")

list_size = sys.getsizeof(cd.pairs)
pair_sizes = sum(sys.getsizeof(slot) for slot in cd.pairs if slot is not None and slot is not SENTINEL)
key_sizes = sum(sys.getsizeof(slot.key) for slot in cd.pairs if slot is not None and slot is not SENTINEL)
value_sizes = sum(sys.getsizeof(slot.value) for slot in cd.pairs if slot is not None and slot is not SENTINEL)
none_slots = sum(1 for slot in cd.pairs if slot is None)
sentinel_slots = sum(1 for slot in cd.pairs if slot is SENTINEL)

print(f"\nCustom dict memory breakdown:")
print(f"  Backing list (pointers):  {list_size:,} bytes")
print(f"  DictPair objects:         {pair_sizes:,} bytes ({N} pairs)")
print(f"  Keys (strings):           {key_sizes:,} bytes")
print(f"  Values (ints):            {value_sizes:,} bytes")
print(f"  Wasted None slots:        {none_slots} slots × 8 bytes/pointer = {none_slots * 8} bytes")
print(f"  Table capacity:           {cd.numPairs} (load factor: {cd.size / cd.numPairs:.2f})")

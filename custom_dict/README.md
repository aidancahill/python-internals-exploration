# CustomDictionary class

A custom Python defined Dictionary/Hash Map, that uses linear probing scan for inserts, retrieval, deletion, and
`__contains__` for the in operator usage.

## Features

- `__size__` method for use of len(), excludes tombstoned entries
- `__contains` method for the use of the in operator
- Default Load Factor - when `len / capacity > 0.7` capacity it resizes and rehashes
all entries skips tombstones

## How It Works

- Hash function: Use Python's built-in `hash()` but modulo by table size
- `__setitem__(key, value)`: Hash key, handle collisions with linear probing (+1 index)
- Handle tombstones for deleted entries (use sentinel value)
- `__getitem__(key)`: Hash and probe until found or empty slot
- Raise `KeyError` if key not found after full table scan
- `__delitem__(key)`: Mark slot as deleted (tombstone), don't shift entries
- `__contains__(key)`: Implement for `in` operator
- `__len__()`: Track count of active entries (excluding tombstones)
- `SentinelObject` instance is used as a marker for deletions

## Limitations

__Why Python's dict is faster:__

- Implementation uses a single array where every slot holds either a key-value pair, None, or a sentinel.
So if the capacity is 256, you have 256 slots, most of them empty wasting space.

__CPython splits it into two separate structures:__

__See__ [PyDictObject (dict)](../pyobject/pyobject_datatypes.md#11-pydictobject-dict)

- dk_indices is the sparse hash table, but it only stores small integers  indices into the dense array. So if your table capacity is 256, each entry is just 1 byte (an int8), not a full key-value-hash triple. That's where the hash maps to via probing, and it just says "the entry you want is at position N in the dense array."

- dk_entries is a dense, compact array with no gaps. Every time you insert a key, it goes into the next available slot appended to the end. No tombstones, no empty holes in between. This is why dicts preserve insertion order since 3.7: the dense array is the insertion order.

- So when you do d = {"a": 1, "b": 2}, hashing "a" might land at index 1 in the sparse table, and hashing "b" at index 3. Those slots just contain 0 and 1 pointers into the dense array where the actual entries live packed together.

- The split table (ma_values) is the other clever bit. When you create a class and make instances, they all tend to have the same attribute names. Instead of each instance's `__dict__` storing its own copy of the keys, they share a single PyDictKeysObject and each instance only keeps its own values array.

- That's massive memory savings when you have thousands of instances of the same class and it's essentially what __slots__ gives you manually, but automatic for the common case.

## Dependencies

Standard library only: `sys`, `time`

# Slots

A comparison of `__slots__` classes versus regular classes, inspecting what each exposes through
`dir()`, `vars()`, and `__dict__`.

## What the Script Does

- Defines `MyClass` with `__slots__ = ('x', 'y', 'z')` and `YourClass` with a standard `__init__`
- Iterates through `dir()`, `vars()`, and `__dict__`/`__slots__` for each class to show how
  attribute storage differs at the class level

## How It Works

When a class defines `__slots__`, CPython's `type.__new__` creates a `member_descriptor` for each
slot name and stores it in the class `__dict__`. These descriptors map attribute names to fixed
memory offsets in each instance, allocated at object creation time.

A regular class has no such descriptors. Instance attributes live in a per-instance `__dict__`
(a hash table), which is why `vars(instance)` returns a dict for regular classes but raises
`TypeError` for slotted instances without `__dict__`.

### What you see in the output

| Inspection      | Slotted class (`MyClass`)           | Regular class (`YourClass`)           |
|-----------------|-------------------------------------|---------------------------------------|
| `dir()`         | Includes `'x'`, `'y'`, `'z'`       | Only inherited attrs until instantiated |
| `vars()`        | Contains `member_descriptor` entries for each slot | Contains standard class attrs (`__init__`, `__dict__`, etc.) |
| `__dict__`      | Has `__slots__` tuple + descriptors | Normal class dict, no slot machinery  |

### MRO lookup results

The script walks `type(obj).__mro__` for each attribute to show where `x`, `y`, `z` resolve:

| Class       | Raw object           | Kind                | Priority |
|-------------|----------------------|---------------------|----------|
| `MyClass`   | `member_descriptor`  | data descriptor     | 1 — wins over instance `__dict__` |
| `YourClass` | not found on any class in MRO | — | 2 — falls through to instance `__dict__` |

Slotted attributes are `member_descriptor` data descriptors that intercept access at priority 1,
before the instance `__dict__` is ever consulted. Regular class attributes don't exist on the class
at all — they only live in the instance `__dict__`.

### Why it matters

- **Memory**: Slotted instances skip the per-instance `__dict__`, saving ~100+ bytes per instance
- **Speed**: Attribute access is a pointer offset lookup instead of a hash table lookup
- **Trade-off**: No dynamic attribute assignment — you can only use the names declared in `__slots__`

## Related PyObjects

- [PyTypeObject (type)](../pyobject/pyobject_datatypes.md#21-pytypeobject-type) — where `__slots__` `member_descriptor` entries live on the class
- [PyDictObject (dict)](../pyobject/pyobject_datatypes.md#11-pydictobject-dict) — the per-instance `__dict__` that slotted classes avoid
- [PyTupleObject (tuple)](../pyobject/pyobject_datatypes.md#10-pytupleobject-tuple) — `__slots__` is stored as a tuple on the class

## Dependencies

Standard library only (no imports)

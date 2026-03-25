# Descriptors

An exploration of Python's descriptor protocol through `@property`, `@classmethod`, and `@staticmethod`
using a `CartesianCoordinate` class.

## What the Script Does

- Defines `CartesianCoordinate` with name-mangled private attributes (`__x`, `__y`)
- Uses `@property` descriptors to expose read-only access to `x` and `y`
- Provides `@classmethod` `from_polar` as an alternate constructor (polar to cartesian conversion)
- Provides `@staticmethod` `distance` as a utility that doesn't need instance or class state
- Implements `__hash__` so instances can be used in sets and as dict keys

## How It Works

### `@property` (data descriptor)

A `property` object implements both `__get__` and `__set__` (even if the setter isn't defined),
making it a **data descriptor**. Data descriptors take priority over instance `__dict__` in CPython's
attribute lookup order (`type(obj).__mro__` → data descriptors → instance `__dict__` → non-data
descriptors). This is why `p.x` calls the getter even if you tried to set `p.x` directly — the
descriptor intercepts it.

### `@classmethod` (non-data descriptor)

A `classmethod` object implements `__get__` but not `__set__`, making it a **non-data descriptor**.
When accessed, `__get__` binds the method to the **class** rather than the instance, so the first
argument is `cls`. This enables alternate constructors like `from_polar` that can be called on
subclasses and return the correct type.

### `@staticmethod` (non-data descriptor)

A `staticmethod` object implements `__get__` to return the raw function without binding it to
anything. No `self`, no `cls` — it's just a regular function namespaced inside the class. Useful
for utility functions that logically belong to the class but don't need access to instance or
class state.

### Regular functions (non-data descriptor)

Plain `function` objects implement `__get__`, making them non-data descriptors too. When you
access `obj.method`, `function.__get__` binds the function to the instance and returns a
`bound method` — that's how `self` gets injected. This is the same descriptor machinery that
powers `@classmethod` and `@staticmethod`; the only difference is *what* `__get__` binds to.
Every regular method call in Python goes through the descriptor protocol.

### MRO lookup results

The script walks `type(obj).__mro__` for each attribute to show where it resolves:

| Attribute    | Raw object       | Kind                | Priority |
|------------- |------------------|---------------------|----------|
| `x`          | `property`       | data descriptor     | 1 — wins over instance `__dict__` |
| `from_polar` | `classmethod`    | non-data descriptor | 3 — instance `__dict__` would win |
| `distance`   | `staticmethod`   | non-data descriptor | 3 — instance `__dict__` would win |
| `__hash__`   | `function`       | non-data descriptor | 3 — instance `__dict__` would win |

## Related PyObjects

- [PyFunctionObject (function)](../pyobject/pyobject_datatypes.md#17-pyfunctionobject-function) — the C struct behind every function; implements `__get__` for method binding
- [PyTypeObject (type)](../pyobject/pyobject_datatypes.md#21-pytypeobject-type) — holds the MRO chain and class `__dict__` where descriptors are stored

## Dependencies

Standard library only: `math`

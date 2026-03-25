# CPython PyObject Internal Data Structures

> ASCII diagrams of the C structs behind every Python object.
> Based on CPython 3.12+ / 3.14-dev source code.

---

## Table of Contents

1.  [PyObject (base)](#1-pyobject-base)
2.  [PyVarObject (variable-size base)](#2-pyvarobject-variable-size-base)
3.  [PyLongObject (int)](#3-pylongobject-int)
4.  [PyBoolObject (bool)](#4-pyboolobject-bool)
5.  [PyFloatObject (float)](#5-pyfloatobject-float)
6.  [PyComplexObject (complex)](#6-pycomplexobject-complex)
7.  [PyUnicodeObject (str)](#7-pyunicodeobject-str)
8.  [PyBytesObject (bytes)](#8-pybytesobject-bytes)
9.  [PyListObject (list)](#9-pylistobject-list)
10. [PyTupleObject (tuple)](#10-pytupleobject-tuple)
11. [PyDictObject (dict)](#11-pydictobject-dict)
12. [PySetObject (set)](#12-pysetobject-set)
13. [_Py_NoneStruct (None)](#13-_py_nonestruct-none)
14. [PySliceObject (slice)](#14-pysliceobject-slice)
15. [rangeobject (range)](#15-rangeobject-range)
16. [PyCellObject (cell)](#16-pycellobject-cell)
17. [PyFunctionObject (function)](#17-pyfunctionobject-function)
18. [PyCodeObject (code)](#18-pycodeobject-code)
19. [PyFrameObject (frame)](#19-pyframeobject-frame)
20. [PyGenObject (generator)](#20-pygenobject-generator)
21. [PyTypeObject (type)](#21-pytypeobject-type)

---

## 1. PyObject (base)

Every single Python object starts with this header.

```
┌─────────────────────────────────────────┐
│             PyObject                    │
├─────────────────────────────────────────┤
│  ob_refcnt   │ Py_ssize_t  (8 bytes)   │  ← reference count
├──────────────┼──────────────────────────┤
│  ob_type     │ PyTypeObject* (8 bytes)  │  ← pointer to type object
└──────────────┴──────────────────────────┘
               Total: 16 bytes

Python: every object
  >>> import sys
  >>> sys.getrefcount(42)   # reads ob_refcnt
  >>> type(obj)             # reads ob_type
```

---

## 2. PyVarObject (variable-size base)

Used by list, tuple, bytes, etc. — anything with a variable number of items.

```
┌─────────────────────────────────────────┐
│            PyVarObject                  │
├─────────────────────────────────────────┤
│  ob_refcnt   │ Py_ssize_t  (8 bytes)   │
├──────────────┼──────────────────────────┤
│  ob_type     │ PyTypeObject* (8 bytes)  │
├──────────────┼──────────────────────────┤
│  ob_size     │ Py_ssize_t  (8 bytes)    │  ← number of items
└──────────────┴──────────────────────────┘
               Total: 24 bytes

Python: len(obj) reads ob_size for tuple, bytes, etc.
```

---

## 3. PyLongObject (int)

Python integers have arbitrary precision. Since CPython 3.12+, a compact
representation packs sign + digit count into a tag field.

```
┌─────────────────────────────────────────────────────────┐
│                    PyLongObject                         │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  lv_tag         │ uintptr_t      (8 bytes)              │  ← sign + ndigits + flags
├─────────────────┼───────────────────────────────────────┤
│  ob_digit[0]    │ uint32_t       (4 bytes)              │  ← first 30-bit digit
├─────────────────┼───────────────────────────────────────┤
│  ob_digit[1]    │ uint32_t       (4 bytes)              │  ← second digit (if needed)
├─────────────────┼───────────────────────────────────────┤
│  ...            │ (more digits as needed)               │
└─────────────────┴───────────────────────────────────────┘

lv_tag bit layout:
  ┌────────────────────────────────────────────┐
  │ bits 3+: ndigits │ bit 2: compact │ 0-1: sign │
  └────────────────────────────────────────────┘
  sign: 0 = positive, 1 = zero, 2 = negative

Small ints (-5 to 256) are pre-allocated singletons.

Python: x = 123456789
  → digits stored in base 2^30 = 1,073,741,824
  → 123456789 fits in one digit (ob_digit[0] = 123456789)
```

---

## 4. PyBoolObject (bool)

Bool is a subclass of int. No separate struct — just two `PyLongObject`
singletons (`Py_True` and `Py_False`) with `ob_type = &PyBool_Type`.

```
┌─────────────────────────────────────────────────────────┐
│        Py_True  (a PyLongObject singleton)              │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ → PyBool_Type  (8 bytes)              │  ← NOT PyLong_Type
├─────────────────┼───────────────────────────────────────┤
│  lv_tag         │ uintptr_t      (8 bytes)              │  ← sign=0, ndigits=1
├─────────────────┼───────────────────────────────────────┤
│  ob_digit[0]    │ 1              (4 bytes)              │  ← the value
└─────────────────┴───────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│        Py_False (a PyLongObject singleton)              │
├─────────────────────────────────────────────────────────┤
│  ...same layout, but lv_tag sign=1 (zero), digit=0...  │
└─────────────────────────────────────────────────────────┘

Python: True is True   # always the same object
        isinstance(True, int)  # True — bool inherits from int
```

---

## 5. PyFloatObject (float)

Simple wrapper around a C `double`.

```
┌─────────────────────────────────────────┐
│            PyFloatObject                │
├─────────────────────────────────────────┤
│  ob_refcnt   │ Py_ssize_t  (8 bytes)   │
├──────────────┼──────────────────────────┤
│  ob_type     │ PyTypeObject* (8 bytes)  │
├──────────────┼──────────────────────────┤
│  ob_fval     │ double        (8 bytes)  │  ← IEEE 754 double
└──────────────┴──────────────────────────┘
               Total: 24 bytes

Python: x = 3.14
  → ob_fval = 3.14
  → sys.getsizeof(3.14) == 24
```

---

## 6. PyComplexObject (complex)

Two C doubles packed together.

```
┌─────────────────────────────────────────┐
│           PyComplexObject               │
├─────────────────────────────────────────┤
│  ob_refcnt   │ Py_ssize_t  (8 bytes)   │
├──────────────┼──────────────────────────┤
│  ob_type     │ PyTypeObject* (8 bytes)  │
├──────────────┼──────────────────────────┤
│  cval.real   │ double        (8 bytes)  │  ← real part
├──────────────┼──────────────────────────┤
│  cval.imag   │ double        (8 bytes)  │  ← imaginary part
└──────────────┴──────────────────────────┘
               Total: 32 bytes

Python: z = 3+4j
  → cval.real = 3.0, cval.imag = 4.0
```

---

## 7. PyUnicodeObject (str)

Strings are the most complex built-in type. Three tiers of structs
depending on content:

### Tier 1: PyASCIIObject (pure ASCII strings)

```
┌─────────────────────────────────────────────────────────┐
│              PyASCIIObject                              │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  length         │ Py_ssize_t     (8 bytes)              │  ← number of code points
├─────────────────┼───────────────────────────────────────┤
│  hash           │ Py_hash_t      (8 bytes)              │  ← cached hash (-1 = not computed)
├─────────────────┼───────────────────────────────────────┤
│  state          │ bitfield       (4 bytes)              │  ← interned, kind, compact, ascii
├─────────────────┼───────────────────────────────────────┤
│  (padding)      │                (4 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  char data[]    │ inline         (length + 1 bytes)     │  ← actual characters (null-terminated)
└─────────────────┴───────────────────────────────────────┘

  state bitfield:
  ┌──────────────────────────────────────────────┐
  │ interned:2 │ kind:3 │ compact:1 │ ascii:1    │
  └──────────────────────────────────────────────┘
  kind: 1 = UCS-1 (1 byte/char), 2 = UCS-2, 4 = UCS-4

  For compact ASCII: state.compact=1, state.ascii=1
  Characters stored INLINE right after the struct — no pointer indirection!
```

### Tier 2: PyCompactUnicodeObject (non-ASCII, e.g. "café")

```
┌─────────────────────────────────────────────────────────┐
│          PyCompactUnicodeObject                         │
├─────────────────────────────────────────────────────────┤
│  ┌─ PyASCIIObject ─────────────────────────────────┐    │
│  │  ob_refcnt, ob_type, length, hash, state        │    │
│  └─────────────────────────────────────────────────┘    │
├─────────────────┼───────────────────────────────────────┤
│  utf8_length    │ Py_ssize_t     (8 bytes)              │  ← length of UTF-8 cache
├─────────────────┼───────────────────────────────────────┤
│  utf8           │ char*          (8 bytes)              │  ← cached UTF-8 (or NULL)
├─────────────────┼───────────────────────────────────────┤
│  UCS data[]     │ inline         (variable)             │  ← UCS-1/2/4 chars inline
└─────────────────┴───────────────────────────────────────┘

  For "café": kind=UCS-1 (all chars fit in 1 byte), 4 chars stored inline
  For "hello世界": kind=UCS-2 (needs 2 bytes per char)
```

### How Python picks the most efficient encoding

```
  "hello"     → PyASCIIObject     + 1 byte/char  (all < 128)
  "café"      → PyCompactUnicode  + 1 byte/char  (all < 256, UCS-1)
  "hello世界"  → PyCompactUnicode  + 2 bytes/char (all < 65536, UCS-2)
  "hello🐍"   → PyCompactUnicode  + 4 bytes/char (needs UCS-4)
```

---

## 8. PyBytesObject (bytes)

Immutable byte sequence stored inline.

```
┌─────────────────────────────────────────────────────────┐
│              PyBytesObject                              │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  ob_size        │ Py_ssize_t     (8 bytes)              │  ← number of bytes
├─────────────────┼───────────────────────────────────────┤
│  ob_shash       │ Py_hash_t      (8 bytes)              │  ← cached hash (-1 = none)
├─────────────────┼───────────────────────────────────────┤
│  ob_sval[0]     │ char                                  │  ← inline byte data
│  ob_sval[1]     │ char                                  │     (ob_size + 1 bytes,
│  ...            │ ...                                   │      null-terminated)
│  ob_sval[n]     │ '\0'                                  │
└─────────────────┴───────────────────────────────────────┘

Python: b = b"hello"
  → ob_size = 5
  → ob_sval = ['h','e','l','l','o','\0']
  → bytes are INLINE, no pointer indirection (like tuple, unlike list)
```

---

## 9. PyListObject (list)

Dynamic array — stores a pointer to a separately allocated array of pointers.

```
┌─────────────────────────────────────────────────────────┐
│              PyListObject                               │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  ob_size        │ Py_ssize_t     (8 bytes)              │  ← len(list)
├─────────────────┼───────────────────────────────────────┤
│  ob_item ───────┼──→ heap-allocated array               │  ← pointer to array
├─────────────────┼───────────────────────────────────────┤
│  allocated      │ Py_ssize_t     (8 bytes)              │  ← total slots allocated
└─────────────────┴───────────────────────────────────────┘
                                 │
                                 ▼
              ┌──────────────────────────────────┐
              │  PyObject* │ PyObject* │ ...     │  ← array of pointers
              │  ┌──┐       ┌──┐       ┌──┐     │     to actual objects
              │  │  │       │  │       │  │     │
              └──┼──┼───────┼──┼───────┼──┼─────┘
                 ▼           ▼           ▼
               obj[0]     obj[1]     obj[2]

Python: lst = [1, "hi", 3.14]
  → ob_size = 3
  → allocated >= 3 (over-allocates for amortized O(1) append)
  → ob_item[0] → PyLongObject(1)
  → ob_item[1] → PyUnicodeObject("hi")
  → ob_item[2] → PyFloatObject(3.14)
```

---

## 10. PyTupleObject (tuple)

Fixed-size — items stored **inline** (no separate allocation).

```
┌─────────────────────────────────────────────────────────┐
│              PyTupleObject                              │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  ob_size        │ Py_ssize_t     (8 bytes)              │  ← len(tuple)
├─────────────────┼───────────────────────────────────────┤
│  ob_item[0]     │ PyObject*      (8 bytes)              │  ← inline pointer to item 0
├─────────────────┼───────────────────────────────────────┤
│  ob_item[1]     │ PyObject*      (8 bytes)              │  ← inline pointer to item 1
├─────────────────┼───────────────────────────────────────┤
│  ...            │ ...                                   │
└─────────────────┴───────────────────────────────────────┘

  Key difference from list:
  ┌────────────────────────────────────────────────────┐
  │  LIST:   struct → pointer → [ptr, ptr, ptr]       │  2 indirections
  │  TUPLE:  struct contains    [ptr, ptr, ptr]       │  1 indirection
  └────────────────────────────────────────────────────┘
  Tuples are faster to access and use less memory.
  Empty tuple () is a singleton.
```

---

## 11. PyDictObject (dict)

Split into a keys table (hash table) and values. Preserves insertion order
since CPython 3.7+.

```
┌─────────────────────────────────────────────────────────┐
│              PyDictObject                               │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt        │ Py_ssize_t      (8 bytes)          │
├───────────────────┼─────────────────────────────────────┤
│  ob_type          │ PyTypeObject*   (8 bytes)           │
├───────────────────┼─────────────────────────────────────┤
│  ma_used          │ Py_ssize_t      (8 bytes)           │  ← len(dict)
├───────────────────┼─────────────────────────────────────┤
│  ma_version_tag   │ uint64_t        (8 bytes)           │  ← version (for specialization)
├───────────────────┼─────────────────────────────────────┤
│  ma_keys ─────────┼──→ PyDictKeysObject                 │  ← hash table + keys
├───────────────────┼─────────────────────────────────────┤
│  ma_values ───────┼──→ PyDictValues (or NULL)           │  ← values (split table)
└───────────────────┴─────────────────────────────────────┘
                          │
       ┌──────────────────┘
       ▼
  ┌─────────────────────────────────────────────────┐
  │          PyDictKeysObject                       │
  ├─────────────────────────────────────────────────┤
  │  dk_log2_size     │ size of hash table = 2^n   │
  │  dk_log2_index_bytes │ bytes per index entry    │
  │  dk_kind          │ DICT_KEYS_GENERAL / UNICODE │
  │  dk_usable        │ remaining usable entries    │
  │  dk_nentries      │ used entries in dk_entries  │
  ├─────────────────────────────────────────────────┤
  │  dk_indices[]     │ hash table → compact index  │  ← sparse index table
  ├─────────────────────────────────────────────────┤
  │  dk_entries[]     │ dense array of:             │  ← dense key-value pairs
  │    ├─ me_hash     │   Py_hash_t                 │
  │    ├─ me_key      │   PyObject*                 │
  │    └─ me_value    │   PyObject*                 │
  └─────────────────────────────────────────────────┘

  Combined table (normal dict):   ma_values = NULL, values in dk_entries
  Split table (instance __dict__): ma_values != NULL, keys shared across instances

  d = {"a": 1, "b": 2}
   dk_indices:  [_, 0, _, 1, _, _, _, _]     (sparse, indexed by hash)
   dk_entries:  [(hash_a, "a", 1),           (dense, insertion order)
                 (hash_b, "b", 2)]
```

---

## 12. PySetObject (set)

Open-addressing hash table with an inline small-table optimization.

```
┌─────────────────────────────────────────────────────────┐
│              PySetObject                                │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  fill           │ Py_ssize_t     (8 bytes)              │  ← active + dummy entries
├─────────────────┼───────────────────────────────────────┤
│  used           │ Py_ssize_t     (8 bytes)              │  ← len(set)
├─────────────────┼───────────────────────────────────────┤
│  mask           │ Py_ssize_t     (8 bytes)              │  ← table_size - 1
├─────────────────┼───────────────────────────────────────┤
│  table ─────────┼──→ setentry[] (or → smalltable)       │  ← pointer to hash table
├─────────────────┼───────────────────────────────────────┤
│  hash           │ Py_hash_t      (8 bytes)              │  ← cached hash (frozenset only)
├─────────────────┼───────────────────────────────────────┤
│  finger         │ Py_ssize_t     (8 bytes)              │  ← search finger for pop()
├─────────────────┼───────────────────────────────────────┤
│  smalltable[0]  │ setentry       (16 bytes)             │  ← inline table for small sets
│  smalltable[1]  │ setentry       (16 bytes)             │     (8 entries, avoids malloc
│  ...            │ ...                                   │      for small sets)
│  smalltable[7]  │ setentry       (16 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  weakreflist    │ PyObject*      (8 bytes)              │
└─────────────────┴───────────────────────────────────────┘

  setentry:
  ┌──────────────────────────────┐
  │  key   │ PyObject*  (8 bytes)│
  │  hash  │ Py_hash_t  (8 bytes)│
  └──────────────────────────────┘

  Small sets (≤8 entries): table points to smalltable (no heap alloc)
  Large sets: table points to heap-allocated setentry array
```

---

## 13. _Py_NoneStruct (None)

None is just a bare PyObject singleton. No extra fields.

```
┌─────────────────────────────────────────┐
│         _Py_NoneStruct                  │
├─────────────────────────────────────────┤
│  ob_refcnt   │ Py_ssize_t  (8 bytes)   │  ← (effectively immortal in 3.12+)
├──────────────┼──────────────────────────┤
│  ob_type     │ → _PyNone_Type (8 bytes) │
└──────────────┴──────────────────────────┘
               Total: 16 bytes
               Exactly ONE instance ever exists.

  Same pattern for:  Py_True, Py_False, Py_Ellipsis, Py_NotImplemented
```

---

## 14. PySliceObject (slice)

Represents `slice(start, stop, step)`.

```
┌─────────────────────────────────────────────────────────┐
│              PySliceObject                              │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  start          │ PyObject*      (8 bytes)              │  ← start (Py_None if omitted)
├─────────────────┼───────────────────────────────────────┤
│  stop           │ PyObject*      (8 bytes)              │  ← stop  (Py_None if omitted)
├─────────────────┼───────────────────────────────────────┤
│  step           │ PyObject*      (8 bytes)              │  ← step  (Py_None if omitted)
└─────────────────┴───────────────────────────────────────┘

Python: a[1:10:2]  →  slice(1, 10, 2)
  → start → PyLongObject(1)
  → stop  → PyLongObject(10)
  → step  → PyLongObject(2)
```

---

## 15. rangeobject (range)

Lazy integer sequence. Stores start/stop/step and precomputed length.

```
┌─────────────────────────────────────────────────────────┐
│              rangeobject                                │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  start          │ PyObject*      (8 bytes)              │  ← PyLong start
├─────────────────┼───────────────────────────────────────┤
│  stop           │ PyObject*      (8 bytes)              │  ← PyLong stop
├─────────────────┼───────────────────────────────────────┤
│  step           │ PyObject*      (8 bytes)              │  ← PyLong step
├─────────────────┼───────────────────────────────────────┤
│  length         │ PyObject*      (8 bytes)              │  ← precomputed PyLong length
└─────────────────┴───────────────────────────────────────┘

Python: range(0, 1000000, 2)
  → Stores ONLY 4 ints, not 500000 values!
  → len() is O(1) via precomputed length
```

---

## 16. PyCellObject (cell)

Used internally for closures — wraps a single variable captured by a nested function.

```
┌─────────────────────────────────────────────────────────┐
│              PyCellObject                               │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t     (8 bytes)             │
├─────────────────┼───────────────────────────────────────┤
│  ob_type        │ PyTypeObject*  (8 bytes)              │
├─────────────────┼───────────────────────────────────────┤
│  ob_ref         │ PyObject*      (8 bytes)              │  ← content (NULL if unbound)
└─────────────────┴───────────────────────────────────────┘

  def outer():
      x = 10              # x lives in a PyCellObject
      def inner():
          return x         # inner's closure has a pointer to the SAME cell
      return inner

  Both outer and inner reference the same PyCellObject.
  If ob_ref is NULL → accessing the variable raises UnboundLocalError.
```

---

## 17. PyFunctionObject (function)

Holds everything Python needs to call a function.

```
┌─────────────────────────────────────────────────────────┐
│              PyFunctionObject                           │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt        │ Py_ssize_t      (8 bytes)          │
├───────────────────┼─────────────────────────────────────┤
│  ob_type          │ PyTypeObject*   (8 bytes)           │
├───────────────────┼─────────────────────────────────────┤
│  func_globals     │ PyObject* (dict)                    │  ← __globals__
├───────────────────┼─────────────────────────────────────┤
│  func_builtins    │ PyObject* (dict)                    │  ← builtins namespace
├───────────────────┼─────────────────────────────────────┤
│  func_name        │ PyObject* (str)                     │  ← __name__
├───────────────────┼─────────────────────────────────────┤
│  func_qualname    │ PyObject* (str)                     │  ← __qualname__
├───────────────────┼─────────────────────────────────────┤
│  func_code        │ PyObject* (code)                    │  ← __code__  ★
├───────────────────┼─────────────────────────────────────┤
│  func_defaults    │ PyObject* (tuple or NULL)           │  ← __defaults__
├───────────────────┼─────────────────────────────────────┤
│  func_kwdefaults  │ PyObject* (dict or NULL)            │  ← __kwdefaults__
├───────────────────┼─────────────────────────────────────┤
│  func_closure     │ PyObject* (tuple of cells or NULL)  │  ← __closure__
├───────────────────┼─────────────────────────────────────┤
│  func_doc         │ PyObject*                           │  ← __doc__
├───────────────────┼─────────────────────────────────────┤
│  func_dict        │ PyObject* (dict or NULL)            │  ← __dict__
├───────────────────┼─────────────────────────────────────┤
│  func_weakreflist │ PyObject*                           │
├───────────────────┼─────────────────────────────────────┤
│  func_module      │ PyObject*                           │  ← __module__
├───────────────────┼─────────────────────────────────────┤
│  func_annotations │ PyObject* (dict or NULL)            │  ← __annotations__
├───────────────────┼─────────────────────────────────────┤
│  func_typeparams  │ PyObject* (tuple or NULL)           │  ← __type_params__ (3.12+)
├───────────────────┼─────────────────────────────────────┤
│  vectorcall       │ vectorcallfunc (8 bytes)            │  ← fast call pointer
├───────────────────┼─────────────────────────────────────┤
│  func_version     │ uint32_t       (4 bytes)            │  ← specialization version
└───────────────────┴─────────────────────────────────────┘

  ★ func_code is the most important field — it contains the bytecode,
    constants, variable names, and everything needed for execution.
```

---

## 18. PyCodeObject (code)

The compiled bytecode. Immutable. Created at compile time.

```
┌─────────────────────────────────────────────────────────┐
│              PyCodeObject                               │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt          │ Py_ssize_t                        │
│  ob_type            │ PyTypeObject*                     │
│  ob_size            │ Py_ssize_t                        │
├─────────────────────┼───────────────────────────────────┤
│  co_argcount        │ int     ← #positional args        │
│  co_posonlyargcount │ int     ← #positional-only args   │
│  co_kwonlyargcount  │ int     ← #keyword-only args      │
│  co_nlocals         │ int     ← #local variables        │
│  co_stacksize       │ int     ← max stack depth         │
│  co_flags           │ int     ← CO_* flags              │
│  co_firstlineno     │ int     ← first source line       │
├─────────────────────┼───────────────────────────────────┤
│  co_consts          │ tuple   ← constants used          │
│  co_names           │ tuple   ← global/attr names       │
│  co_localsplusnames │ tuple   ← local+cell+free names   │
│  co_localspluskinds │ bytes   ← kind of each local var  │
│  co_filename        │ str     ← source file             │
│  co_name            │ str     ← function name           │
│  co_qualname        │ str     ← qualified name          │
│  co_linetable       │ bytes   ← line number table       │
│  co_exceptiontable  │ bytes   ← exception handling info │
├─────────────────────┼───────────────────────────────────┤
│  co_code_adaptive[] │ _Py_CODEUNIT[]  (flexible array)  │  ← THE BYTECODE ★
└─────────────────────┴───────────────────────────────────┘

  Python:
    >>> def foo(a, b=1): return a + b
    >>> foo.__code__.co_argcount      # 2
    >>> foo.__code__.co_consts        # (None, 1)
    >>> foo.__code__.co_varnames      # ('a', 'b')
    >>> dis.dis(foo)                  # shows co_code_adaptive bytecode
```

---

## 19. PyFrameObject (frame)

Since Python 3.11, frames are split: a lightweight `_PyInterpreterFrame`
lives on the C stack; `PyFrameObject` is a heap wrapper created on demand.

```
┌─────────────────────────────────────────────────────────┐
│     PyFrameObject (heap object, created lazily)         │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt      │ Py_ssize_t                            │
│  ob_type        │ PyTypeObject*                         │
├─────────────────┼───────────────────────────────────────┤
│  f_back         │ PyFrameObject*  ← previous frame      │
│  f_frame ───────┼──→ _PyInterpreterFrame                │
│  f_trace        │ PyObject*       ← trace function      │
│  f_lineno       │ int             ← current line        │
│  f_trace_lines  │ char            ← trace lines?        │
│  f_trace_opcodes│ char            ← trace opcodes?      │
└─────────────────┴───────────────────────────────────────┘
         │
         │ f_frame
         ▼
┌─────────────────────────────────────────────────────────┐
│   _PyInterpreterFrame (lives on C stack or inline)      │
├─────────────────────────────────────────────────────────┤
│  f_executable   │ PyObject*  (code object)              │
│  previous       │ _PyInterpreterFrame*                  │
│  f_funcobj      │ PyObject*  (function object)          │
│  f_globals      │ PyObject*  (globals dict)             │
│  f_builtins     │ PyObject*  (builtins dict)            │
│  f_locals       │ PyObject*  (locals, may be NULL)      │
│  frame_obj      │ PyFrameObject* (back-pointer)         │
│  instr_ptr      │ _Py_CODEUNIT*  (instruction pointer)  │  ★
│  stacktop       │ int                                   │
│  return_offset  │ uint16_t                              │
│  owner          │ char (THREAD/GENERATOR/etc.)          │
├─────────────────┼───────────────────────────────────────┤
│  localsplus[0]  │ PyObject*  ← local var 0              │  ← locals + cells +
│  localsplus[1]  │ PyObject*  ← local var 1              │     frees + eval stack
│  ...            │ ...                                   │     all in one array
│  localsplus[n]  │ PyObject*  ← top of stack             │
└─────────────────┴───────────────────────────────────────┘

  ★ instr_ptr is the "program counter" — points to the current bytecode instruction.

  The localsplus array is a single contiguous block:
  ┌──────────┬───────────┬──────────┬──────────────┐
  │  locals  │  cells    │  frees   │  eval stack  │
  └──────────┴───────────┴──────────┴──────────────┘
  0          co_nlocals             co_nlocalsplus   stacktop
```

---

## 20. PyGenObject (generator)

A suspended function. Embeds an `_PyInterpreterFrame` inline so the
generator's locals survive between `next()` calls.

```
┌─────────────────────────────────────────────────────────┐
│              PyGenObject                                │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt        │ Py_ssize_t                          │
│  ob_type          │ PyTypeObject*                       │
├───────────────────┼─────────────────────────────────────┤
│  gi_name          │ PyObject* (str)                     │
│  gi_qualname      │ PyObject* (str)                     │
│  gi_weakreflist   │ PyObject*                           │
│  gi_exc_state     │ _PyErr_StackItem                    │  ← saved exception state
│  gi_origin_or_    │ PyObject*                           │
│    finalizer      │                                     │
├───────────────────┼─────────────────────────────────────┤
│  gi_hooks_inited  │ char                                │
│  gi_closed        │ char                                │  ← is generator closed?
│  gi_running_async │ char                                │
│  gi_frame_state   │ int8_t (CREATED/SUSPENDED/          │  ← current state
│                   │         EXECUTING/COMPLETED)        │
├───────────────────┼─────────────────────────────────────┤
│  gi_iframe[]      │ _PyInterpreterFrame (inline)        │  ← embedded frame ★
│    ├─ f_executable│                                     │
│    ├─ instr_ptr   │  ← resumes execution HERE           │
│    ├─ localsplus[]│  ← locals + stack preserved          │
│    └─ ...         │                                     │
└───────────────────┴─────────────────────────────────────┘

  ★ The frame is stored INSIDE the generator object — this is why
    generator locals persist between yield/next() calls.

  def count():
      x = 0
      while True:
          yield x       ← gi_frame_state = SUSPENDED, instr_ptr saved here
          x += 1

  g = count()
  next(g)  →  resumes from instr_ptr, x is in gi_iframe.localsplus[0]
```

---

## 21. PyTypeObject (type)

The "type of types." Every `ob_type` pointer in Python leads here.
This is the biggest struct — only key fields shown.

```
┌─────────────────────────────────────────────────────────┐
│              PyTypeObject                               │
├─────────────────────────────────────────────────────────┤
│  ob_refcnt          │ Py_ssize_t                        │
│  ob_type            │ → metaclass (usually &PyType_Type)│
│  ob_size            │ Py_ssize_t                        │
├─────────────────────┼───────────────────────────────────┤
│  tp_name            │ const char*    ← "module.name"    │
│  tp_basicsize       │ Py_ssize_t     ← instance size    │
│  tp_itemsize        │ Py_ssize_t     ← per-item size    │
├─────────────────────┼───────────────────────────────────┤
│  ── Core Slots ──────────────────────────────────────── │
│  tp_dealloc         │ destructor     ← __del__ / free   │
│  tp_repr            │ reprfunc       ← __repr__         │
│  tp_hash            │ hashfunc       ← __hash__         │
│  tp_call            │ ternaryfunc    ← __call__         │
│  tp_str             │ reprfunc       ← __str__          │
│  tp_getattro        │ getattrofunc   ← __getattribute__ │  ★
│  tp_setattro        │ setattrofunc   ← __setattr__      │  ★
├─────────────────────┼───────────────────────────────────┤
│  ── Protocol Suites ─────────────────────────────────── │
│  tp_as_number       │ PyNumberMethods*   ← +, -, *, ... │
│  tp_as_sequence     │ PySequenceMethods* ← [], len, ... │
│  tp_as_mapping      │ PyMappingMethods*  ← [], keys,... │
│  tp_as_async        │ PyAsyncMethods*    ← await, ...   │
│  tp_as_buffer       │ PyBufferProcs*     ← buffer proto │
├─────────────────────┼───────────────────────────────────┤
│  ── Descriptor Protocol ─────────────────────────────── │
│  tp_descr_get       │ descrgetfunc   ← __get__          │  ★
│  tp_descr_set       │ descrsetfunc   ← __set__          │  ★
├─────────────────────┼───────────────────────────────────┤
│  ── Object Creation ─────────────────────────────────── │
│  tp_init            │ initproc       ← __init__         │
│  tp_alloc           │ allocfunc      ← memory alloc     │
│  tp_new             │ newfunc        ← __new__          │
│  tp_free            │ freefunc       ← memory free      │
├─────────────────────┼───────────────────────────────────┤
│  ── Inheritance & MRO ───────────────────────────────── │
│  tp_base            │ PyTypeObject*  ← base class       │
│  tp_bases           │ PyObject* (tuple) ← all bases     │
│  tp_mro             │ PyObject* (tuple) ← MRO           │
│  tp_dict            │ PyObject* (dict)  ← type.__dict__ │
│  tp_dictoffset      │ Py_ssize_t ← offset of inst dict  │
├─────────────────────┼───────────────────────────────────┤
│  ── GC & Misc ───────────────────────────────────────── │
│  tp_traverse        │ traverseproc   ← GC traversal     │
│  tp_clear           │ inquiry        ← GC clear refs    │
│  tp_richcompare     │ richcmpfunc    ← __eq__, __lt__   │
│  tp_iter            │ getiterfunc    ← __iter__          │
│  tp_iternext        │ iternextfunc   ← __next__         │
│  tp_methods         │ PyMethodDef*   ← method table     │
│  tp_members         │ PyMemberDef*   ← member table     │
│  tp_getset          │ PyGetSetDef*   ← getset table     │
│  tp_flags           │ unsigned long  ← Py_TPFLAGS_*     │
│  tp_doc             │ const char*    ← docstring         │
│  tp_weaklist        │ PyObject*                         │
│  tp_version_tag     │ unsigned int   ← attr cache ver   │
│  tp_finalize        │ destructor     ← PEP 442 __del__  │
│  tp_vectorcall      │ vectorcallfunc ← fast call        │
└─────────────────────┴───────────────────────────────────┘

  ★ These slots are what implement the attribute lookup order:
    tp_getattro  →  default impl checks tp_descr_get / tp_descr_set
                    to distinguish data vs non-data descriptors

  The metaclass hierarchy:
  ┌──────────────────────────────────────────────────┐
  │  int(42).ob_type       → PyLong_Type             │
  │  PyLong_Type.ob_type   → PyType_Type             │
  │  PyType_Type.ob_type   → PyType_Type  (self!)    │
  └──────────────────────────────────────────────────┘
     type(42) is int
     type(int) is type
     type(type) is type    ← the fixed point
```

---

## Quick Size Comparison

```
┌──────────────┬─────────────────────┬─────────────────────────────┐
│ Type         │ Struct Size (bytes) │ Notes                       │
├──────────────┼─────────────────────┼─────────────────────────────┤
│ None         │ 16                  │ singleton, just PyObject    │
│ float        │ 24                  │ PyObject + 1 double         │
│ int (small)  │ ~28                 │ PyObject + tag + 1 digit    │
│ complex      │ 32                  │ PyObject + 2 doubles        │
│ bool         │ ~28                 │ same as int (subclass)      │
│ cell         │ 24                  │ PyObject + 1 pointer        │
│ slice        │ 40                  │ PyObject + 3 pointers       │
│ range        │ 48                  │ PyObject + 4 pointers       │
│ bytes        │ 33 + len            │ PyVarObject + hash + inline │
│ str (ASCII)  │ ~41 + len           │ PyASCIIObject + inline      │
│ tuple (n)    │ 24 + 8n             │ PyVarObject + inline ptrs   │
│ list         │ 40                  │ (+ separate array on heap)  │
│ dict         │ 48                  │ (+ keys/values on heap)     │
│ set          │ ~200                │ (includes inline smalltable)│
│ function     │ ~152                │ many PyObject* fields       │
│ code         │ ~150 + bytecode     │ the big one                 │
│ generator    │ ~96 + frame         │ embeds interpreter frame    │
│ type         │ ~400+               │ the biggest struct          │
└──────────────┴─────────────────────┴─────────────────────────────┘

All sizes assume 64-bit platform (8-byte pointers, 8-byte Py_ssize_t).
Actual sizes may vary with CPython version and compile-time options.
```

# Python Bytecode Analysis

Disassembly and profiling of function calls, iterables/sequences, and attribute access to understand
where CPython spends time and memory at the instruction level.

## Analyses

- [**Function Call Overhead**](func_call_overhead_output.md) - Regular functions, lambdas, and `__call__` instances
  all produce identical caller bytecode. Performance differences live in C-level dispatch, not bytecode.

- [**Iterables: List Comp vs Generator vs Map**](map_gen_list_comp_output.md) - Runtime vs memory tradeoffs
  between eager (`LIST_APPEND`) and lazy (`YIELD_VALUE` / iterator) evaluation strategies.

- [**Attribute Access: `__dict__` vs `__slots__`**](attr_access_output.md) - Identical `LOAD_ATTR` bytecode,
  but the C-level lookup differs: hash-table through the descriptor protocol vs direct memory-offset indexing.

## Related PyObjects

- [PyFunctionObject (function)](../pyobject/pyobject_datatypes.md#17-pyfunctionobject-function) — underlying C struct for all function calls
- [PyCodeObject (code)](../pyobject/pyobject_datatypes.md#18-pycodeobject-code) — compiled bytecode that `dis` disassembles
- [PyFrameObject (frame)](../pyobject/pyobject_datatypes.md#19-pyframeobject-frame) — execution frame; generators wrap a frozen one
- [PyListObject (list)](../pyobject/pyobject_datatypes.md#9-pylistobject-list) — dynamic array behind list comprehensions
- [PyGenObject (generator)](../pyobject/pyobject_datatypes.md#20-pygenobject-generator) — lazy iterator wrapping a suspended frame
- [PyDictObject (dict)](../pyobject/pyobject_datatypes.md#11-pydictobject-dict) — instance `__dict__` used in regular attribute access
- [PyTypeObject (type)](../pyobject/pyobject_datatypes.md#21-pytypeobject-type) — holds the MRO and descriptor machinery for attribute lookup

## Performance Bottlenecks

- Python's `for` loops involve high interpretation overhead and C function dispatching per iteration
- The compiler performs constant folding (e.g. `24 * 60 * 60` becomes a single `LOAD_CONST`)

## Dependencies

Standard library: `sys`, `time`, `dis`, `re`, `io`
Custom import: `mem_profiler.py`

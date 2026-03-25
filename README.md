# Python Internals

A collection of explorations into CPython's internals through bytecode disassembly, memory profiling, and object model analysis.

## Bytecode Analysis Conclusions

### Function Call Overhead

Regular functions, `__call__` instances, and lambdas all produce identical bytecode at the call site:
`LOAD_GLOBAL -> LOAD_CONST -> CALL_FUNCTION -> RETURN_VALUE`. The overhead difference lives in CPython's
C-level descriptor protocol dispatch, not in the bytecode itself. Lambdas compile to the same
CST -> AST -> bytecode instructions as regular functions, offering no execution efficiency gain.

### Iterables and Sequences

|Sequence/Iterable|Runtime|Memory|
|-----------------|-------|------|
|    list comp    |  5.6s |38.4mb|
|    generator    |  5.8s |0.017mb|
|    map          |  7.1s |0.0001mb|

List comprehension is fastest but memory-heavy because `LIST_APPEND` builds a dynamic array (contiguous
allocated memory that resizes). Generators are lazy with a small footprint, creating an iterator that wraps
a frozen stack frame and yields values one at a time. Map is the laziest with the smallest footprint but
slowest, creating an iterator with a pointer to the expression and the sequence it operates over.

### Attribute Access: `__dict__` vs `__slots__`

Both produce identical bytecode at the function level. The performance difference is at the C level:
regular attribute access goes through `__getattribute__` and the descriptor protocol (hash-table lookup),
while `__slots__` does a direct pointer-offset lookup into memory addresses pre-allocated during `__new__`.
Slots instances also have a smaller memory footprint due to the absence of a per-instance `__dict__`.

## Projects

- [**byte_code**](byte_code/) - Bytecode disassembly and performance analysis of function calls, iterables, and attribute access
- [**mem_profiler**](mem_profiler/) - Memory profiler built on `tracemalloc` and `gc` for tracking allocations and GC behavior
- [**custom_dict**](custom_dict/) - Custom dictionary implementation using linear probing
- [**descriptors**](descriptors/) - Descriptor protocol exploration
- [**pyobject**](pyobject/) - CPython object model analysis
- [**slots**](slots/) - `__slots__` implementation details

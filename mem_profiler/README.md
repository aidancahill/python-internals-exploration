# Memory Profiler

A Python memory profiler built on top of `tracemalloc` and `gc` to track allocations, detect memory leaks, and inspect garbage collection behavior.

## Features

- **Context manager** (`with MemoryTracker():`) — wraps any block of code and reports top allocations, peak memory, and GC stats on exit
- **Decorator** (`@track_memory`) - wraps a function with the same profiling
- **Deep object sizing** (`tracker.total_obj_memory(obj)`) - BFS traversal of an object's reference graph to compute true recursive memory usage
- **GC diff reporting** - shows garbage collection activity *caused by* the profiled code, not lifetime totals
- **CLI entry point** - profile any script from the command line
- **Nested tracker support** - decorators inside CLI-profiled scripts work without crashing

## Usage

### Context Manager

```python
from memory_tracker import MemoryTracker

with MemoryTracker() as tracker:
    data = [i ** 2 for i in range(1_000_000)]
    print(f"Deep size of data: {tracker.total_obj_memory(data) / (1024**2):.2f}MB")
```

### Decorator

```python
from memory_tracker import track_memory

@track_memory
def process_data():
    big_list = [0] * 10_000_000
    return sum(big_list)

process_data()
```

### CLI

```bash
python memory_tracker.py target_script.py
```

## Report Output

The profiler prints a report containing:

- **Top 10 allocations by line** — which lines of your code allocated the most memory (tracemalloc snapshot diff, filtered to exclude profiler internals)
- **Peak memory** — maximum memory above baseline during execution (subtracts profiler overhead)
- **GC stats by generation** — collections triggered, objects collected, and uncollectable objects, diffed between enter and exit

```
-------------------------------------------------- |
circular_ref.py:22 |  ~0.00048065MB
-------------------------------------------------- |
circular_ref.py:21 |  ~0.00043488MB
-------------------------------------------------- |
Peak memory used ~0.3158493MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            3             4           0
1            0             0           0
2            0             0           0
```

## How It Works

### tracemalloc Snapshots

`tracemalloc` hooks into CPython's memory allocator and records every allocation with its source file and line number. The profiler takes a snapshot on enter and exit, then diffs them with `.compare_to()` to find which lines increased their memory usage.

### Peak Memory

`tracemalloc.get_traced_memory()` returns the current and peak memory traced since `start()`. The profiler subtracts its own baseline (captured after taking the initial snapshot) to approximate only the user's peak usage.

### GC Stats

`gc.get_stats()` returns collection counts per generation. The profiler captures before and after, then subtracts to show only the GC activity caused by the profiled code. High generation-0 collections suggest heavy object churn. Generation-2 activity suggests long-lived objects or cycles that survived multiple collection passes.

### Deep Object Sizing (total_obj_memory)

`sys.getsizeof()` only measures shallow size, a list of strings reports the size of the pointer array, not the strings themselves. `total_obj_memory` does a BFS using `gc.get_referents()` to walk the full reference graph from a root object, summing `getsizeof` at each node. A seen set (keyed by `id()`) prevents cycles from causing infinite loops. The traversal filters out `type`, `ModuleType`, and `FunctionType` to avoid walking into Python's runtime infrastructure.

## Limitations

- **Self-measurement noise**: The profiler's own data structures (snapshots, sets, lists) are allocated during profiling. The baseline subtraction and filename filtering reduce this but can't eliminate it entirely. Production profilers like `memray` solve this by hooking into `malloc` at the C level.
- **`uncollectable` is rarely nonzero in modern Python**: PEP 442 (Python 3.4+) improved finalization so the GC can handle most cycles with `__del__`. Objects only become truly uncollectable if `__del__` resurrects them by creating new external references. The tracemalloc diff (persistent allocations that never freed) is a more reliable leak signal.
- **`total_obj_memory` is a manual tool**: Automatic reporting of new objects created during a block is inherently noisy because the profiler can't cleanly distinguish its own objects from the user's at the Python level.

## Related PyObjects

- [PyListObject (list)](../pyobject/pyobject_datatypes.md#9-pylistobject-list) — dynamic array whose resize allocations show up in profiling output
- [PySetObject (set)](../pyobject/pyobject_datatypes.md#12-pysetobject-set) — used internally for the `seen` set in BFS object traversal
- [PyObject (base)](../pyobject/pyobject_datatypes.md#1-pyobject-base) — `ob_refcnt` is what the reference counting system tracks; GC handles cycles beyond that

## Dependencies

Standard library only: `tracemalloc`, `gc`, `sys`, `functools`, `collections`, `types`

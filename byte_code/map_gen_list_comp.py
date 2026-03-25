import dis
import time
import sys
import io
import re

import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from mem_profiler.memory_tracker import MemoryTracker

def with_list_comp(n):
    return [x**2 for x in range(n)]

def with_generator(n):
    return (x**2 for x in range(n))

def with_map(n):
    return map(lambda x: x**2, range(n))

n=1_000_000
functions = (with_list_comp, with_generator, with_map)

for func in functions:
    f = io.StringIO()
    # Disassemble iterable/sequence type
    dis.dis(func, file=f)
    output = f.getvalue()
    filtered_output = re.sub(r'/mnt/c/Users/aidan/Documents/cont_ed/python projects/python_internals/byte_code/', '', output)
    filtered_output = re.sub(r'Disassembly of <code object .+>:\n', '', filtered_output)

    # Filter out path_to_executable
    print("=" * 50)
    print(f"{func.__name__}")
    print("=" * 50)
    print(filtered_output)

    # Benchmark memory profile and runtime
    start = time.perf_counter()
    with MemoryTracker() as tracker:
        nested = func(n)
        shallow = __import__('sys').getsizeof(nested)
        deep = tracker.total_obj_memory(nested)
        print(f"Shallow size: {shallow} bytes")
        print(f"Deep size:    {deep} bytes ({deep / (1024**2):.4f}MB)")
        print(f"Ratio:        {deep / shallow:.1f}x")

    print("-" * 50)
    fractional_secs = time.perf_counter() - start
    print(f"Function run time: {(fractional_secs / 1.23)}s")


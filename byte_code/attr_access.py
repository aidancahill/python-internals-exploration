import dis
import time
import sys
import io
import re

import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from mem_profiler.memory_tracker import MemoryTracker


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class PointSlots:
    __slots__ = ['x', 'y']

    def __init__(self, x, y):
        self.x = x
        self.y = y


def access_point(p):
    return p.x

def access_point_slots(p):
    return p.x

n = 1_000_000

for cls, func in ((Point, access_point), (PointSlots, access_point_slots)):
    point = cls(1, 2)
    print("=" * 50)
    print(f"{cls.__name__}")
    print("=" * 50)

    # Disassemble __init__ (STORE_ATTR)
    f = io.StringIO()
    dis.dis(cls.__init__, file=f)
    output = f.getvalue()
    output = re.sub(r'/mnt/c/Users/aidan/Documents/cont_ed/python projects/python_internals/byte_code/', '', output)
    output = re.sub(r'Disassembly of <code object .+>:\n', '', output)
    print("__init__ bytecode (STORE_ATTR):")
    print(output)


    # Disassemble attribute access (LOAD_ATTR)
    f = io.StringIO()
    dis.dis(func, file=f)
    output = f.getvalue()
    output = re.sub(r'/mnt/c/Users/aidan/Documents/cont_ed/python projects/python_internals/byte_code/', '', output)
    output = re.sub(r'Disassembly of <code object .+>:\n', '', output)
    print("p.x access bytecode (LOAD_ATTR):")
    print(output)

    # Show descriptor type for 'x'
    descriptor = cls.__dict__.get('x')
    if descriptor is None:
        print(f"'x' lookup: p.__dict__['x'] (hash table lookup)")
    else:
        print(f"'x' descriptor: {type(descriptor).__name__} → {descriptor}")
        print(f"'x' lookup: fixed memory offset (no hash table)")
    print()


    with MemoryTracker() as tracker:
        for i in range(0, n):
            point = cls(1, 2)
            point.x
            point.y

    start = time.perf_counter()
    for i in range(0, n):
        point.x
        point.y

    print("-" * 50)
    fractional_secs = time.perf_counter() - start
    print(f"Attr access time: {(fractional_secs / 1.23)}s")

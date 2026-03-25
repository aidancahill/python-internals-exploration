import dis
import time
import sys
import io
import re

import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from mem_profiler.memory_tracker import MemoryTracker



def regular_function(x):
    return x + 1

lambda_func = lambda x: x + 1

class Callable:
    def __call__(self, x):
        return x + 1

instance_call = Callable()

# CALL overhead (LOAD, argument setup, CALL_FUNCTION, etc.)
def call_regular(n):
    return regular_function(n)

def call_lambda(n):
    return lambda_func(n)

def call_instance(n):
    return instance_call(n)

callers = {
    "regular_function(n)": call_regular,
    "lambda_func(n)": call_lambda,
    "instance_call(n)": call_instance,
}

CALL_OPCODES = {"CALL_FUNCTION", "CALL_METHOD", "PRECALL", "CALL"}

n = 1_000_000

for name, caller in callers.items():
    print("=" * 50)
    print(name)
    print("=" * 50)

    # Disassemble function calls
    f = io.StringIO()
    dis.dis(caller, file=f)
    print(f.getvalue())

    with MemoryTracker() as tracker:
        for i in range(0, n):
            call = caller(1)

    start = time.perf_counter()
    for i in range(0, n):
        call = caller(1)

    print("-" * 50)
    fractional_secs = time.perf_counter() - start
    print(f"Function call time: {(fractional_secs / 1.23)}s")

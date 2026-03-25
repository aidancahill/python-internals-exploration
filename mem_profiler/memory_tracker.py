import gc
import sys
import tracemalloc
import functools
from collections import deque
import types


class MemoryTracker:
    def __init__(self):
        self.before = None
        self.after = None
        self.peak = None
        self.gc_before = None
        self.gc_after = None
        self.baseline_mem = None
        self.was_tracing = None

    def __enter__(self):
        self.was_tracing = tracemalloc.is_tracing()
        if not self.was_tracing:
            tracemalloc.start()
        self.before = tracemalloc.take_snapshot()
        self.gc_before = gc.get_stats()
        _, self.baseline_mem = tracemalloc.get_traced_memory()
        return self

    def total_obj_memory(self, obj):
        """BFS traversal of an object's reference graph.
        Returns total recursive memory in bytes.
        Use manually: tracker.total_obj_memory(my_object)"""
        default_size = sys.getsizeof(0)
        seen = set()
        total_mem = 0

        queue = deque([obj])

        while queue:
            next_obj = queue.popleft()
            if id(next_obj) in seen:
                continue
            else:
                seen.add(id(next_obj))
                total_mem += sys.getsizeof(next_obj, default_size)
                referents = gc.get_referents(next_obj)

                for referent in referents:
                    if id(referent) not in seen and not isinstance(referent, (type, types.ModuleType, types.FunctionType)):
                        queue.append(referent)

        return total_mem

    def compare_before_after(self):
        _, peak = tracemalloc.get_traced_memory()

        self.peak = peak - self.baseline_mem
        self.gc_after = gc.get_stats()

        top_stats = self.after.compare_to(self.before, 'lineno')

        print("-" * 50, "|")
        for index, stat in enumerate(top_stats[:10], 1):
            for line in stat.traceback:
                if "memory_tracker.py" not in line.filename and "tracemalloc.py" not in line.filename and "<frozen" not in line.filename:
                    print(f"{line.filename.split('/')[-1]}:{line.lineno} | ", end=" ")
                    print(f"~{round(stat.size_diff / (1024**2), 8)}MB")
                    print("-" * 50, "|")

        print(f"Peak memory used ~{round(self.peak / (1024**2), 8)}MB")
        print("-" * 50, "|")
        print(f"{'Generation| ':<10}{'Collections| ':<10}{'Collected| ':<10}{'Uncollectable':<10}")

        gc_total_stats = [{} for i in range(len(self.gc_after))]
        for index in range(len(self.gc_after)):
            for key, value in self.gc_after[index].items():
                gc_total_stats[index][key] = value

            for key, value in self.gc_before[index].items():
                gc_total_stats[index][key] -= value

        for index, generation in enumerate(gc_total_stats):
            print(f"{index:<13}{generation['collections']:<14}{generation['collected']:<12}{generation['uncollectable']:<13}")

    def __exit__(self, exc_type, exc_value, exc_traceback):
        self.after = tracemalloc.take_snapshot()
        self.compare_before_after()
        if not self.was_tracing:
            tracemalloc.stop()


def track_memory(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"{func.__name__}() Memory Usage / Garbage Collection")
        with MemoryTracker():
            result = func(*args, **kwargs)
            return result
    return wrapper


if __name__ == "__main__":
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        try:
            with open(file_path, 'r') as f:
                file_content = f.read()

            code = compile(file_content, file_path, 'exec')
            with MemoryTracker():
                exec(code, {"__name__": "__main__"})

        except FileNotFoundError:
            print(f"Error: The file '{file_path}' was not found.")
        except Exception as e:
            print(f"An error occurred during execution: {e}")
    else:
        print("Usage: python memory_tracker.py <script.py>")
        sys.exit(1)

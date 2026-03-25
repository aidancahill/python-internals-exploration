# Program output for [map_gen_list_comp.py](./map_gen_list_comp.py)

This python program disassembles all three iterable/sequence types into their respective bytecode

|Sequence/Iterable|Runtime|Memory|
|-----------------|-------|------|
|    list comp    |  5.6s |38.4mb|
|    genrator     |  5.8s |0.017mb|
|    map          |  7.1s |0.0001mb|

- list comp is fastest but has large memory footprint, generator is slightly slower but significantly smaller
memory footprint, and map has the smallest memory footprint but slowest runtime

- Use list comp when data is small or runtime is necessary without memory considerations, map can be used for efficient
memory usage, make the trade off to generator when data is large and runtime constrained

- List comprehension uses the LIST_APPEND internally just like a for loop will, underlying the list is a
dynamic array/contiguous block of allocated memory. This explains the larger memory usage and garbage collections
as they are show the underlying dynamic array going through the resize process

- The generator function's underlying bytecode and memory allocation shows its "lazyiness", meaning when a generator function is
called it creates the generator object (a type of iterator) before code execution happens which wraps the frozen stack frame of the
function. The memory footprint is small because of nature of the generator object being a type of iterator it produces values
one by one, rather than creating a complete list of values in memory at once

- The map function also is considered lazy because it creates the map object which is a type of iterator as well, creating items
on demand, internally creating a pointer to the expression and the iterator its sequencing over

```
--------------------------------------------------
with_list_comp Bytecode
--------------------------------------------------
 11           0 LOAD_CONST               1 (<code object <listcomp> at 0x713fa8f7d840, file "map_gen_list_comp.py", line 11>)
              2 LOAD_CONST               2 ('with_list_comp.<locals>.<listcomp>')
              4 MAKE_FUNCTION            0
              6 LOAD_GLOBAL              0 (range)
              8 LOAD_FAST                0 (n)
             10 CALL_FUNCTION            1
             12 GET_ITER
             14 CALL_FUNCTION            1
             16 RETURN_VALUE

 11           0 BUILD_LIST               0
              2 LOAD_FAST                0 (.0)
        >>    4 FOR_ITER                 6 (to 18)
              6 STORE_FAST               1 (x)
              8 LOAD_FAST                1 (x)
             10 LOAD_CONST               0 (2)
             12 BINARY_POWER
             14 LIST_APPEND              2
             16 JUMP_ABSOLUTE            2 (to 4)
        >>   18 RETURN_VALUE

--------------------------------------------------
Run time : 5.612197512859191e-06s
Shallow size: 8448728 bytes
Deep size:    40317652 bytes (38.4499MB)
Ratio:        4.8x
-------------------------------------------------- |
map_gen_list_comp.py:11 |  ~38.44981003MB
-------------------------------------------------- |
map_gen_list_comp.py:42 |  ~0.00047302MB
-------------------------------------------------- |
map_gen_list_comp.py:39 |  ~0.00040436MB
-------------------------------------------------- |
Peak memory used ~108.5776062MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            1307          11          0
1            119           0           0
2            1             0           0
--------------------------------------------------
with_generator Bytecode
--------------------------------------------------
 14           0 LOAD_CONST               1 (<code object <genexpr> at 0x713fa8f7d9a0, file "map_gen_list_comp.py", line 14>)
              2 LOAD_CONST               2 ('with_generator.<locals>.<genexpr>')
              4 MAKE_FUNCTION            0
              6 LOAD_GLOBAL              0 (range)
              8 LOAD_FAST                0 (n)
             10 CALL_FUNCTION            1
             12 GET_ITER
             14 CALL_FUNCTION            1
             16 RETURN_VALUE

              0 GEN_START                0

 14           2 LOAD_FAST                0 (.0)
        >>    4 FOR_ITER                 7 (to 20)
              6 STORE_FAST               1 (x)
              8 LOAD_FAST                1 (x)
             10 LOAD_CONST               0 (2)
             12 BINARY_POWER
             14 YIELD_VALUE
             16 POP_TOP
             18 JUMP_ABSOLUTE            2 (to 4)
        >>   20 LOAD_CONST               1 (None)
             22 RETURN_VALUE

--------------------------------------------------
Run time : 5.824389281622097e-06s
Shallow size: 104 bytes
Deep size:    17797 bytes (0.0170MB)
Ratio:        171.1x
-------------------------------------------------- |
map_gen_list_comp.py:14 |  ~0.00054169MB
-------------------------------------------------- |
Peak memory used ~0.01300812MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            0             0           0
1            0             0           0
2            0             0           0
--------------------------------------------------
with_map Bytecode
--------------------------------------------------
 17           0 LOAD_GLOBAL              0 (map)
              2 LOAD_CONST               1 (<code object <lambda> at 0x713fa8f7db00, file "map_gen_list_comp.py", line 17>)
              4 LOAD_CONST               2 ('with_map.<locals>.<lambda>')
              6 MAKE_FUNCTION            0
              8 LOAD_GLOBAL              1 (range)
             10 LOAD_FAST                0 (n)
             12 CALL_FUNCTION            1
             14 CALL_FUNCTION            2
             16 RETURN_VALUE

 17           0 LOAD_FAST                0 (x)
              2 LOAD_CONST               1 (2)
              4 BINARY_POWER
              6 RETURN_VALUE

--------------------------------------------------
Run time : 7.126830060156138e-06s
Shallow size: 48 bytes
Deep size:    144 bytes (0.0001MB)
Ratio:        3.0x
-------------------------------------------------- |
map_gen_list_comp.py:17 |  ~0.00022888MB
-------------------------------------------------- |
Peak memory used ~0.00074387MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            0             0           0
1            0             0           0
2            0             0           0

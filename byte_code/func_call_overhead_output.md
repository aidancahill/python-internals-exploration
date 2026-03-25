# Program output for [func_call_overhead.py](./func_call_overhead.py)

This python program disassembles all three calling methods into their respective bytecode.

- All three have identical bytecode at the call site: LOAD_GLOBAL → LOAD_CONST →
CALL_FUNCTION → RETURN_VALUE

- The overhead difference for instance_call isn't visible in the caller's bytecode;
it happens inside CALL_FUNCTION at the C level, where CPython has to look up __call__
on the instance via the descriptor protocol (an extra indirection compared to calling a plain function)

- Lambda function call has the same bytecode as the regular function call inheritly, lambdas take a single
expression, so the C compiler CST->AST->Bytecode instruction are the same. Giving no real efficiency gain to
the actual execution of those instructions

```
==================================================
regular_function(n)
==================================================
 25           0 LOAD_GLOBAL              0 (regular_function)
              2 LOAD_FAST                0 (n)
              4 CALL_FUNCTION            1
              6 RETURN_VALUE

-------------------------------------------------- |
func_call_overhead.py:53 |  ~0.00040436MB
-------------------------------------------------- |
func_call_overhead.py:55 |  ~0.00038147MB
-------------------------------------------------- |
func_call_overhead.py:25 |  ~0.00038147MB
-------------------------------------------------- |
func_call_overhead.py:24 |  ~3.433e-05MB
-------------------------------------------------- |
Peak memory used ~0.00201035MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            0             0           0
1            0             0           0
2            0             0           0
--------------------------------------------------
Function call time: 0.12975726097399118s
==================================================
lambda_func(n)
==================================================
 28           0 LOAD_GLOBAL              0 (lambda_func)
              2 LOAD_FAST                0 (n)
              4 CALL_FUNCTION            1
              6 RETURN_VALUE

-------------------------------------------------- |
func_call_overhead.py:55 |  ~0.00038147MB
-------------------------------------------------- |
func_call_overhead.py:28 |  ~0.00038147MB
-------------------------------------------------- |
func_call_overhead.py:27 |  ~3.433e-05MB
-------------------------------------------------- |
func_call_overhead.py:54 |  ~2.67e-05MB
-------------------------------------------------- |
Peak memory used ~0.00101852MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            0             0           0
1            0             0           0
2            0             0           0
--------------------------------------------------
Function call time: 0.1347430121949571s
==================================================
instance_call(n)
==================================================
 31           0 LOAD_GLOBAL              0 (instance_call)
              2 LOAD_FAST                0 (n)
              4 CALL_FUNCTION            1
              6 RETURN_VALUE

-------------------------------------------------- |
func_call_overhead.py:31 |  ~0.0003891MB
-------------------------------------------------- |
func_call_overhead.py:55 |  ~0.00038147MB
-------------------------------------------------- |
func_call_overhead.py:30 |  ~3.433e-05MB
-------------------------------------------------- |
func_call_overhead.py:54 |  ~2.67e-05MB
-------------------------------------------------- |
Peak memory used ~0.00102615MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            0             0           0
1            0             0           0
2            0             0           0
--------------------------------------------------
Function call time: 0.19879096910632899s
```

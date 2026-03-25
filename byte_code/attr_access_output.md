# Program output for [attr_access.py](./attr_access.py)

This python program disassembles two classes __init__, and attribute access wrapped in function calls such that
their bytecode can be analyzed

- The overhead difference for access_point, and access_point_slots isn't visible in the functions bytecode;
it happens inside the function at the C level, where CPython has to look up the attribute
on the instance via the descriptor protocol getattribute, however slots circumvents this and does a
pointer index lookup into dedicated memory addresses allocated during object creation in __new__

- The PointSlots instance has a smaller memory footprint than Point instance because of the implementation
of the Point class's instance dictionary

- Attribute access time difference between the two instances is slightly favoring the PointSlots because its direct
lookup in the memory offset versus the hash table lookup in the Point instance. Not significant enough to directly use
a slotted class strictly for speed of lookup

```
==================================================
Point
==================================================
__init__ bytecode (STORE_ATTR):
 13           0 LOAD_FAST                1 (x)
              2 LOAD_FAST                0 (self)
              4 STORE_ATTR               0 (x)

 14           6 LOAD_FAST                2 (y)
              8 LOAD_FAST                0 (self)
             10 STORE_ATTR               1 (y)
             12 LOAD_CONST               0 (None)
             14 RETURN_VALUE

p.x access bytecode (LOAD_ATTR):
 26           0 LOAD_FAST                0 (p)
              2 LOAD_ATTR                0 (x)
              4 RETURN_VALUE

'x' lookup: p.__dict__['x'] (hash table lookup)

--------------------------------------------------
Attr access time: 1.2638818382118011s
-------------------------------------------------- |
attr_access.py:68 |  ~0.00040436MB
-------------------------------------------------- |
attr_access.py:71 |  ~4.578e-05MB
-------------------------------------------------- |
attr_access.py:13 |  ~3.815e-05MB
-------------------------------------------------- |
Peak memory used ~0.001297MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            0             0           0
1            0             0           0
2            0             0           0
==================================================
PointSlots
==================================================
__init__ bytecode (STORE_ATTR):
 21           0 LOAD_FAST                1 (x)
              2 LOAD_FAST                0 (self)
              4 STORE_ATTR               0 (x)

 22           6 LOAD_FAST                2 (y)
              8 LOAD_FAST                0 (self)
             10 STORE_ATTR               1 (y)
             12 LOAD_CONST               0 (None)
             14 RETURN_VALUE

p.x access bytecode (LOAD_ATTR):
 29           0 LOAD_FAST                0 (p)
              2 LOAD_ATTR                0 (x)
              4 RETURN_VALUE

'x' descriptor: member_descriptor → <member 'x' of 'PointSlots' objects>
'x' lookup: fixed memory offset (no hash table)

--------------------------------------------------
Attr access time: 1.0006671975607173s
-------------------------------------------------- |
attr_access.py:71 |  ~4.578e-05MB
-------------------------------------------------- |
attr_access.py:70 |  ~2.67e-05MB
-------------------------------------------------- |
Peak memory used ~0.00054741MB
-------------------------------------------------- |
Generation| Collections| Collected| Uncollectable
0            0             0           0
1            0             0           0
2            0             0           0
```

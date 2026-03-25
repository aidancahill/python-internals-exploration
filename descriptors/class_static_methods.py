class CartesianCoordinate:

    def __init__(self, x, y):
        self.__x = x
        self.__y = y

    @property
    def x(self):
        """x cartesian coordinate"""
        return self.__x

    @property
    def y(self):
        """y cartesian coordinate"""
        return self.__y

    def __hash__(self):
        return hash((self.x, self.y))

    @classmethod
    def from_polar(cls, r, theta):
        import math
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        return cls(x, y)

    @staticmethod
    def distance(coord1, coord2):
        return ((coord1.x - coord2.x) ** 2 + (coord1.y - coord2.y) ** 2) ** 0.5


import math

# Regular __init__
p1 = CartesianCoordinate(3, 4)
print(f"p1 from __init__: x={p1.x}, y={p1.y}")

# Classmethod alternate constructor (polar: r=5, theta=45 degrees)
p2 = CartesianCoordinate.from_polar(5, math.pi / 4)
print(f"p2 from_polar(5, pi/4): x={p2.x:.2f}, y={p2.y:.2f}")

# Staticmethod
dist = CartesianCoordinate.distance(p1, p2)
print(f"Distance between p1 and p2: {dist:.2f}")

print(f"Hashed cartesian coordinates {hash(p1), hash(p2)}")

# MRO attribute lookup order
# obj.attr resolves by walking type(obj).__mro__ in order:
#   1. Data descriptors (defines __get__ AND __set__)  — @property, __slots__ member_descriptor
#   2. Instance __dict__
#   3. Non-data descriptors (defines __get__ only)     — @classmethod, @staticmethod, regular methods

print("\n" + "=" * 50)
print("MRO attribute lookup order")
print("=" * 50)

print(f"\nMRO chain: {[c.__name__ for c in CartesianCoordinate.__mro__]}")

for attr_name in ('x', 'from_polar', 'distance', '__hash__'):
    for cls in CartesianCoordinate.__mro__:
        if attr_name in cls.__dict__:
            desc = cls.__dict__[attr_name]
            has_get = hasattr(type(desc), '__get__')
            has_set = hasattr(type(desc), '__set__')

            if has_get and has_set:
                kind = "data descriptor"
                priority = "1 (wins over instance __dict__)"
            elif has_get:
                kind = "non-data descriptor"
                priority = "3 (instance __dict__ wins over this)"
            else:
                kind = "plain attribute"
                priority = "2 (found in instance __dict__)"

            print(f"\n  {attr_name}:")
            print(f"    found on:   {cls.__name__}")
            print(f"    raw object: {type(desc).__name__}")
            print(f"    kind:       {kind}")
            print(f"    priority:   {priority}")
            break

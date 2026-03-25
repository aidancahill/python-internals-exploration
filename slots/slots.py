class MyClass:
    __slots__ = ('x', 'y', 'z')

class YourClass:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z 

my_dir = dir(MyClass)
my_vars = vars(MyClass)
slots = MyClass.__dict__['__slots__']

for magic in (my_dir, my_vars, slots):
    print('------------------------------------------------')
    for dunder in magic:
        print(dunder)

your_dir = dir(YourClass)
your_vars = vars(YourClass)
your_dict = YourClass.__dict__


for magic in (your_dir, your_vars, your_dict):
    print('************************************************')
    for dunder in magic:
        print(dunder)

# MRO attribute lookup order
# obj.attr resolves by walking type(obj).__mro__ in order:
#   1. Data descriptors (defines __get__ AND __set__)  — @property, __slots__ member_descriptor
#   2. Instance __dict__
#   3. Non-data descriptors (defines __get__ only)     — @classmethod, @staticmethod, regular methods

print("\n" + "=" * 50)
print("MRO attribute lookup order")
print("=" * 50)

for cls, label in ((MyClass, "Slotted"), (YourClass, "Regular")):
    print(f"\n{label}: {cls.__name__}")
    print(f"  MRO chain: {[c.__name__ for c in cls.__mro__]}")

    for attr_name in ('x', 'y', 'z'):
        for mro_cls in cls.__mro__:
            if attr_name in mro_cls.__dict__:
                desc = mro_cls.__dict__[attr_name]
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

                print(f"\n    {attr_name}:")
                print(f"      found on:   {mro_cls.__name__}")
                print(f"      raw object: {type(desc).__name__}")
                print(f"      kind:       {kind}")
                print(f"      priority:   {priority}")
                break
        else:
            print(f"\n    {attr_name}:")
            print(f"      not found on any class in MRO")
            print(f"      lookup falls to instance __dict__ at priority 2")


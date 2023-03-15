def calk(a:int , b:int):
    print(a+b)


calk(1, 2)

class Foo:
    def __init__(self, name:str, age:int):
        self.name = name
        self.age = age

    def print_age(self):
        print(self.age)


foo = Foo("name", 18)
foo.print_age()

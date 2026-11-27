class Turtle:
    def say(self):
        print('不积跬步无以至千里')

class Cat:
    def say(self):
        print('喵喵喵')

class Dog:
    def say(self):
        print('哟吼, 我是一只修狗')

class PresentGift(object):
    tu = Turtle()
    ca = Cat()
    do = Dog()
    def say(self):
        self.tu.say()
        self.ca.say()
        self.do.say()
p = PresentGift()
p.say()
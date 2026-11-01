class Tile:
    def __init__(self, x, y):
        self.x = x
        self.y = y

        self.closed = False
        self.start = False
        self.explored = False
        self.end = False
        self.obstacle = False

        self.gCost = 0
        self.hCost = 0
        self.parent = None

    def fCost(self):
        return self.gCost + self.hCost


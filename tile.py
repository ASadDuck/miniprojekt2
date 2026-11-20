import pygame as pg


class Tile:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.rect = pg.Rect(x, y, size, size)

        self.closed = False
        self.start = False
        self.explored = False
        self.end = False
        self.obstacle = False
        self.path = False

        self.mountain = False
        self.river = False
        self.pathway = False

        self.gCost = 0
        self.hCost = 0
        self.parent = None

    def fCost(self):
        if self.start:    return 0
        if self.obstacle: return -1
        return self.gCost + self.hCost

    def color(self):
        if self.start:      return (0, 255, 0)
        if self.end:        return (255, 0, 0)
        if self.obstacle:   return (10, 10, 10)
        if self.closed:     return (125, 125, 125)
        if self.explored:   return (150, 150, 150)
        if self.path:       return (100, 200, 100)
        return (255, 255, 255)

#this is supposed to be the D in hCost
    def state(self):
        if self.mountain:   return 4
        if self.river:      return 2
        if self.pathway:    return 0.5
        return 1

    def draw(self, surface):
        pg.draw.rect(surface, self.color(), self.rect)
        pg.draw.rect(surface, (180, 180, 180), self.rect, 1)


# TODO
# Algoritmen (duh)
# tærrentyper (kunne lige så godt have et tærrentype property, hvor vægge så er -1 ligesom minecraft)
# altid mulig sti (skal se på java koden for det)
# Måske implementation af Dijkstra og Breadth First?
# 

import pygame as pg


class Tile:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.rect = pg.Rect(x, y, size, size)

        self.closed = False
        self.start = False      #opt 1
        self.explored = False
        self.end = False        #opt 2
        self.obstacle = False   #opt 4
        self.path = False       #opt 3

        self.krampus = False       #opt 8
        self.wice = False   #opt 7
        self.ice = False      #opt 6
        self.pathway = False    #opt 5

        self.gCost = float("inf")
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
        if self.explored:   return (150, 150, 150)
        if self.pathway:    return (71, 42, 31)
        if self.ice:        return (0, 0, 200)
        if self.wice:       return (120, 120, 120)
        if self.krampus:    return (255, 0, 0)
        if self.path:       return (100, 200, 100) #technically clear but wtv
        if self.closed:     return (125, 125, 125)

        return (255, 255, 255)

    def sprite(self):
        if self.start:      return "start.png"
        if self.end:        return "endhouse.png"
        # if self.pathway:    return (71, 42, 31) couldnt think of anything for this one
        if self.ice:        return "ice.png"
        if self.wice:       return "brittle_ice.png"
        if self.krampus:    return "krampus.png"

        return "snow_clear.png"



    def state(self):
        if self.wice:   return 4
        if self.ice:      return 2
        if self.pathway:    return 0.3
        if self.krampus:       return 999999
        return 1

    def draw(self, surface):
        pg.draw.rect(surface, self.color(), self.rect)
        pg.draw.rect(surface, (180, 180, 180), self.rect, 1) #adds borders, could mess with sprites (it doesnt, the images are above the borders)



    def reset(self):
        self.__init__(self.x, self.y, self.size)


import random
import sys

import pygame as pg
import pygame_widgets

import tile

pg.init()

# own vars
screen_size = (500, 500)
#sys.setrecursionlimit(200000)
square_size = 25 # increase  recursion limit for squares smaller than 20
tile_dict = {}
cooldown = 100

# pygame vars and stuff
screen = pg.display.set_mode((screen_size))
pg.display.set_caption("A* pathfinding")
clock = pg.time.Clock()
mouse = pg.mouse



def main():
    last = pg.time.get_ticks()
    running = True
    create_map()
    place_start_end()
    print(tile_dict)

    while running:
        now = pg.time.get_ticks()
        events = pg.event.get()
        for event in events:
            if event.type == pg.QUIT:
                running = False

        if mouse.get_pressed(num_buttons=3)[0] and now - last >= cooldown :
            cur_pos = mouse.get_pos()

            tile_dict[(cur_pos[0]//square_size, cur_pos[1]//square_size)].explored = True

            last = pg.time.get_ticks()

        if mouse.get_pressed(num_buttons=3)[2] and now - last >= cooldown:
            tile_dict.clear()
            create_map()
            place_start_end()
            last = pg.time.get_ticks()

        for tile in tile_dict.values():
            tile.draw(screen)
        
        pg.display.flip()
        clock.tick(60)


# recursive method that adds a new tile on every recursion (codingbat my beloved)
def create_map(x=0, y=0):
    if y >= screen_size[1]:
        return
    if x >= screen_size[0]:
        create_map(0, y + square_size)
        return
    tile_dict[(x / square_size, y / square_size)] = tile.Tile(x,y,square_size)
    create_map(x + square_size, y)

# randomly picks start and end squares
def place_start_end():
    start = random.choice(list(tile_dict.keys()))
    end = random.choice(list(tile_dict.keys()))
    while start == end:
        end = random.choice(list(tile_dict.keys()))
    tile_dict[start].start = True
    tile_dict[end].end = True

if __name__ == "__main__":
    main()

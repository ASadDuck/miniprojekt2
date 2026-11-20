import random
import sys

import math

import pygame as pg # ensure it's pygame-ce

import tile

pg.init()

# own vars
screen_size = (500, 500)
#sys.setrecursionlimit(200000)
square_size = 25 # increase  recursion limit for squares smaller than 20, can also be any size
im_not_creative_enough_to_think_of_a_name_right_now_so_this_is_the_variable_name = screen_size[0]/square_size
if isinstance(im_not_creative_enough_to_think_of_a_name_right_now_so_this_is_the_variable_name, float):
    new_size = math.ceil(im_not_creative_enough_to_think_of_a_name_right_now_so_this_is_the_variable_name) * square_size
    screen_size = (new_size, new_size)

open_list = []
closed_list = []

end_tile = (0, 0)

print(screen_size)
tile_dict = {}
cooldown = 100

# pygame vars and stuff
screen = pg.display.set_mode(screen_size)
pg.display.set_caption("A* pathfinding")
clock = pg.time.Clock()
mouse = pg.mouse
font = pg.font.Font("calibri-regular.ttf", abs(square_size-5))


def main():

    last = pg.time.get_ticks()
    running = True
    map_pipeline()
    print(open_list)

    while running:
        now = pg.time.get_ticks()
        events = pg.event.get()
        for event in events:
            if event.type == pg.QUIT:
                running = False

        if len(open_list) != 0:
            new_dict = {}
            for cord in open_list:
                tile_dict[cord].hCost = h_cost(cord)
                new_dict[cord] = tile_dict[cord].fCost()
            open_list.clear()
            new_dict = sorted(new_dict.items(), key=lambda t:t[1])
            
            for item in new_dict:
                open_list.append(item)

            q = open_list[0]
            open_list.pop(0)
            for x in range(-1, 1):
                for y in range(-1, 1):
                    if not oob((q[0] + x,q[1] + y)) and x != 0 and y != 0 or not tile_dict[q].obstacle:
                        open_list.append((x,y))



        if mouse.get_pressed(num_buttons=3)[0] and now - last >= cooldown/2:
            cur_pos = mouse.get_pos()
            clicked_tile = tile_dict[(cur_pos[0]//square_size, cur_pos[1]//square_size)]
            if clicked_tile != clicked_tile.obstacle: clicked_tile.explored = True

            last = pg.time.get_ticks()

        if mouse.get_pressed(num_buttons=3)[2] and now - last >= cooldown:
            map_pipeline()
            last = pg.time.get_ticks()

        for tile in tile_dict.values():
            tile.draw(screen)
            text = font.render(f"{tile.fCost()}", True, (0, 0, 0))
            screen.blit(text, (tile.x, tile.y))
        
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
    open_list.append(start)
    tile_dict[end].end = True
    end_tile = end

def place_obstacles(obstacle_num = 20):
    choice_list = []
    print()
    while len(choice_list) < obstacle_num:
        choice = random.choice(list(tile_dict.keys()))
        print(choice)
        if choice not in choice_list or not tile_dict[choice].start or not tile_dict[choice].end:
            choice_list.append(choice)

    for key in choice_list:
        tile_dict[key].obstacle = True
    print(len(choice_list))

def map_pipeline():
    tile_dict.clear()
    create_map()
    place_start_end()
    place_obstacles()

def h_cost(start_tile):
    end_tile = (10, 10)
    dx = abs(tile_dict[start_tile].x - tile_dict[end_tile].x)
    dy = abs(tile_dict[start_tile].y - tile_dict[end_tile].y)
    return tile_dict[start_tile].state() * (dx + dy)



def oob(tile):
    if tile not in tile_dict:
        return True
    return False


if __name__ == "__main__":
    main()

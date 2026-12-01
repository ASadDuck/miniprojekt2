import random
import sys
import os
import json

import math
from math import hypot

import pygame as pg # ensure it's pygame-ce
import pygame_widgets
from pygame_widgets.button import Button, ButtonArray
from pygame_widgets.slider import Slider
from pygame_widgets.textbox import TextBox

import tile

pg.init()

sys.setrecursionlimit(200000)

"ATTENTION!!!! VARS YOU SHOULD CHANGE AND PLAY AROUND WITH HERE"
square_size = 25 # increase  recursion limit for squares smaller than 20, can also be any size
"yeah that's it, everything else can be fiddled with in the program"

# own vars
screen_size = (500, 500)
im_not_creative_enough_to_think_of_a_name_right_now_so_this_is_the_variable_name = screen_size[0]/square_size
if isinstance(im_not_creative_enough_to_think_of_a_name_right_now_so_this_is_the_variable_name, float):
    new_size = math.ceil(im_not_creative_enough_to_think_of_a_name_right_now_so_this_is_the_variable_name) * square_size
    screen_size = (new_size, new_size)
active = False
mouse_paint = None
smallest_state = 1

open_list = []
closed_list = []
# object_perc = 25 replaced with the value from obstslider
types = ("start", "end", "obstacle", "motiv", "ice", "wice", "krampus")
with open("presets.json", "r", encoding="utf-8") as file:
    preset_file = json.load(file)
debug = False
swapped = False

print(screen_size)
tile_dict = {}
cooldown = 150

# pygame vars and stuff
screen = pg.display.set_mode(screen_size)
# surface = pg.Surface(screen_size, pg.SRCALPHA) # surely it'll be useful this time (it wasnt, i just feel bad deleting it again)
pg.display.set_caption("A* pathfinding | CHRISTMAS EDITION! (press c to activate)")
icon = pg.image.load("templogo.png")
pg.display.set_icon(icon)
christmas_mode_image = pg.image.load("christmas_hat.png") # nevermind im a fucking genius
clock = pg.time.Clock()
mouse = pg.mouse
font = pg.font.Font("calibri-regular.ttf", abs(square_size//2))
not_square_font = pg.font.Font("calibri-regular.ttf", abs(20))
ver_font = pg.font.Font("calibri-regular.ttf", 20)
ver_text = ver_font.render("version number 3.1.0", color=(40,40,40), antialias=True)
ver_font.set_point_size(50) #possibly the laziest way i've done something in this entire project
debug_text = ver_font.render("DEBUG MODE ACTIVE!!!", color=(255,255,0), antialias=True)


toggle_start = Button(screen, 0, screen_size[1], screen_size[0] // 2, 60,
                      text="Toggle Start", onClick=lambda: startstop(), pressedColour=(200,200,0), colour=(200,0,0),
                      hoverColour=(200,0,0), textHAlign= "centre")


#sliders are impossible to make pretty, im giving up NOW. know i tried
obst_slider = Slider(screen, 0, screen_size[1]+60, screen_size[0] // 3, 30, handleRadius=15, min=0, max=100, step=1, initial=25)
num_output = TextBox(screen, screen_size[1]/2-obst_slider.getWidth()/3-10, obst_slider.getY(), obst_slider.getWidth()/3+10, obst_slider.getHeight()+10,
                         fontSize=25, textHAlign="centre", font=not_square_font)
num_output.disable()


#image stuff
image_list = os.listdir("sprites")
treated_images = {}
explored_images = {}
fin_images = {}
for image in image_list:
    curmage = pg.image.load(f"sprites/{image}").convert()
    curmage = pg.transform.smoothscale(curmage, (square_size, square_size))
    curmage.set_colorkey((0,0,0))
    treated_images[image] = curmage

#should have just done borders to begin with, still works, just very ugly
    # explorages = curmage.copy()
    # explorages.fill((20,20,20), special_flags=pg.BLEND_RGB_ADD)
    # explorages.set_colorkey((20,20,20))
    # explored_images[image] = explorages
    #
    # finages = curmage.copy()
    # finages.fill((0,200,0), special_flags=pg.BLEND_RGB_ADD)
    # finages.set_colorkey((0,200,0))
    # fin_images[image] = finages


def main():
    global debug
    last = pg.time.get_ticks()
    running = True
    map_pipeline()
    screen = pg.display.set_mode((screen_size[0]+80, screen_size[1]+120))
    fin_path = []
    christmas = False

    array_names = ("Start", "Clear", "Pathway", "Mountain", "End", "Obstacle", "River", "Evil")
    preset_names = ("Over the\nHill", "Something wicked\nthis way\ncomes", "Avatar", "Load_1", "Load_2", "Load_3")
    painting_array = ButtonArray(screen, screen_size[0] // 2, screen_size[1], screen_size[0] // 2, 120, (2, 4),
                                 textHAlign="centre",
                                 texts=array_names, border=5,
                                 onClicks=(lambda: set_paint("start"), lambda: set_paint("clear"),
                                           lambda: set_paint("motiv"), lambda: set_paint("Wice"),
                                           lambda: set_paint("end"), lambda: set_paint("obst"),
                                           lambda: set_paint("ice"), lambda: set_paint("krampus")))

    preset_array = ButtonArray(screen, screen_size[0], 0, 80, screen_size[1], (1,6),
                               textHAlign="centre", textVAlign="centre", #this just doesnt work as i want it to, and adding some ugly function to fix it is not worth it to me
                               texts=preset_names, border=2,
                               onClicks=(lambda: choose_preset("mf_line"), lambda: choose_preset("ambush"),
                                         lambda: choose_preset("donut"), lambda: choose_preset("save_1"),
                                         lambda: choose_preset("save_2"), lambda: choose_preset("save_3"))
                               )
    save_array = ButtonArray(screen, screen_size[0], screen_size[1], 80, screen.get_height() - screen_size[1], (1,3),
                               textHAlign="centre",
                               texts=("Save_1", "Save_2", "Save_3"), border=2,
                               onClicks=(lambda: override_preset("save_1"), lambda: override_preset("save_2"),
                                         lambda: override_preset("save_3"))
                               )

    while running:
        now = pg.time.get_ticks()
        keys_pressed = pg.key.get_pressed()


        #boilerplate
        events = pg.event.get()
        for event in events:
            if event.type == pg.QUIT:
                running = False

        # noinspection unreachable-code
        # ^gotta be there or my IDE thinks it's unreachable
        # our "while" loop in the pseudo, also sorts the list
        if len(open_list) != 0 and active:
            for cord in open_list:
                tile_dict[cord].hCost = h_cost(cord)
            open_list.sort(key=lambda c: tile_dict[c].fCost())

            # explored tiles go to the closed list
            q = open_list.pop(0)
            closed_list.append(q)

            # if it's at the end, then draw the path, if not, keep checking neighbors
            if q == end_tile:
                open_list.clear()
                fin_path.append(end_tile)
                while tile_dict[q].parent != start_tile:
                    momma = tile_dict[q].parent
                    fin_path.append(momma)
                    tile_dict[momma].explored = False
                    tile_dict[momma].path = True
                    q = momma
                fin_path.append(start_tile)
            else:
                for x in range(-1, 2): # TWO here, not one, TWO
                    for y in range(-1, 2):
                        if x == 0 and y == 0:
                            continue
                        n = (q[0] + x, q[1] + y)
                        if oob(n) or tile_dict[n].obstacle:
                            continue
                        if n in closed_list:
                            continue
                        new_gCost = tile_dict[q].gCost + round(hypot(x, y) * 10 * tile_dict[n].state())
                        if new_gCost >= tile_dict[n].gCost:
                            continue
                        tile_dict[n].gCost = new_gCost
                        tile_dict[n].explored = True
                        tile_dict[n].parent = q
                        if n not in open_list:
                            open_list.append(n)


        if mouse.get_pressed(num_buttons=3)[0] and now - last >= cooldown/2:
            cur_pos = mouse.get_pos()

            clicked_tile = (cur_pos[0]//square_size, cur_pos[1]//square_size)
            last = pg.time.get_ticks()
            # print(f"tile: {clicked_tile}, paint: {mouse_paint}, oob:{oob(clicked_tile)}")
            if not oob(clicked_tile):
                if mouse_paint == "start":
                    swap_start(clicked_tile)
                    reset()
                if mouse_paint == "end":
                    swap_end(clicked_tile)
                    reset()
                if mouse_paint == "obst" and not tile_dict[clicked_tile].start and not tile_dict[clicked_tile].end:
                    tile_dict[clicked_tile].reset()
                    tile_dict[clicked_tile].obstacle = True
                if mouse_paint == "clear":
                    tile_dict[clicked_tile].reset()
                if mouse_paint == "motiv":
                    tile_dict[clicked_tile].reset()
                    tile_dict[clicked_tile].motiv = True
                if mouse_paint == "ice":
                    tile_dict[clicked_tile].reset()
                    tile_dict[clicked_tile].ice = True
                if mouse_paint == "Wice":
                    tile_dict[clicked_tile].reset()
                    tile_dict[clicked_tile].wice = True
                if mouse_paint == "krampus":
                    tile_dict[clicked_tile].reset()
                    tile_dict[clicked_tile].krampus = True

        num_output.setText(f"{obst_slider.getValue()}%")
        #resets board
        if (mouse.get_pressed(num_buttons=3)[2] or keys_pressed[pg.K_r]) and now - last >= cooldown:
            fin_path.clear()
            map_pipeline()
            last = pg.time.get_ticks()

        if keys_pressed[pg.K_c] and now - last >= cooldown:
            christmas = not christmas
            labels = christmas_mode(christmas)
            set_array_names(painting_array, labels[0])
            set_array_names(preset_array, labels[1])
            last = pg.time.get_ticks()

        if keys_pressed[pg.K_d] and now - last >= cooldown:
            debug = not debug
            last = pg.time.get_ticks()

        if keys_pressed[pg.K_SPACE] and now - last >= cooldown:
            startstop()
            last = pg.time.get_ticks()

        # draws the tiles with their fcost

        for t in tile_dict.values():
            if t.path:
                t.draw(screen)
                pg.draw.rect(screen, (0, 200, 0), t.rect, 3)
            elif t.explored and not t.start and not t.end:
                t.draw(screen)
                pg.draw.rect(screen, (20, 20, 20), t.rect, 3)
            else: t.draw(screen)
            if t.fCost() == float("inf"): text = font.render("0", True, (0, 0, 0))
            else: text = font.render(f"{t.fCost()}", True, (0, 0, 0))
            if christmas:
                if not t.obstacle:
                    if t.path:
                        # screen.blit(fin_images[t.sprite()], (t.x, t.y))
                        screen.blit(treated_images[t.sprite()], (t.x, t.y))
                        pg.draw.rect(screen, (0, 200, 0), t.rect, 3)
                    elif t.explored and not t.start and not t.end:
                        # screen.blit(explored_images[t.sprite()], (t.x, t.y))
                        screen.blit(treated_images[t.sprite()], (t.x, t.y))
                        pg.draw.rect(screen, (20, 20, 20), t.rect, 3)
                    else:
                        screen.blit(treated_images[t.sprite()], (t.x, t.y))
            screen.blit(text, (t.x, t.y))

        if debug:
            screen.blit(debug_text, (0,0))

        screen.blit(ver_text, (0, screen.get_height()-ver_text.get_height()))
        pygame_widgets.update(events)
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
def random_start_end():
    global start_tile
    global end_tile
    start = random.choice(list(tile_dict.keys()))
    end = random.choice(list(tile_dict.keys()))
    while start == end:
        end = random.choice(list(tile_dict.keys()))
    tile_dict[start].start = True
    tile_dict[start].gCost = 0
    open_list.append(start)
    start_tile = start
    tile_dict[end].end = True
    end_tile = end

def swap_start(t):
    global start_tile
    if oob(t): return
    global end_tile, swapped
    if t == end_tile and not swapped:
        swapped = True
        swap_end(start_tile)
    swapped = False

    tile_dict[start_tile].gCost = float("inf")
    tile_dict[start_tile].start = False
    start_tile = t
    tile_dict[t].gCost = 0
    tile_dict[t].start = True

    open_list.clear()
    closed_list.clear()
    open_list.append(t)
    tile_dict[t].obstacle = False

def swap_end(t):
    global end_tile
    if oob(t): return
    global start_tile, swapped
    if t == start_tile and not swapped:
        swapped = True
        swap_start(end_tile)
    swapped = False

    tile_dict[end_tile].end = False
    end_tile = t
    tile_dict[t].end = True
    tile_dict[t].obstacle = False


def place_obstacles(obstacle_per = 30):
    choice_list = []
    obstacle_num = len(tile_dict) * (obstacle_per/100)
    if len(tile_dict) <= obstacle_num:
        obstacle_num = len(tile_dict) - 2
    while len(choice_list) < obstacle_num:
        choice = random.choice(list(tile_dict.keys()))
        if choice not in choice_list and not tile_dict[choice].start and not tile_dict[choice].end:
            choice_list.append(choice)

    for key in choice_list:
        tile_dict[key].obstacle = True

def manual_object(t):
    t.obstacle = True

#shitty pipeline, some clears are somewhere else. go hunt
def map_pipeline():
    global smallest_state
    smallest_state = 1
    open_list.clear()
    closed_list.clear()
    tile_dict.clear()
    create_map()
    random_start_end()
    place_obstacles(obst_slider.getValue())

def h_cost(cur_tile):
    dx = abs(cur_tile[0] - end_tile[0])
    dy = abs(cur_tile[1] - end_tile[1])
    return int((10 * (dx + dy) + (14 - 2 * 10) * min(dx, dy)) * smallest_state)

def startstop():
    global active, smallest_state
    active = not active
    if active:
        smallest_state = min((t.state() for t in tile_dict.values()
                        if not t.obstacle and not t.start), default = 1)
        color = (0,200,0)
    else: color = (200,0,0) #not unreachable, your IDE lies to you
    toggle_start.hoverColour = color
    toggle_start.colour = color
    toggle_start.inactiveColour = color

def set_paint(state):
    global mouse_paint
    mouse_paint = state

def choose_preset(preset):
    if debug:
        override_preset(preset)
        return
    if not preset_file[preset]: return
    global start_tile, end_tile
    open_list.clear()
    closed_list.clear()
    tile_dict.clear()
    create_map()
    for key, flags in preset_file[preset].items():
        pos = tuple(map(float, key.split(",")))
        if oob(pos):                    # preset saved at a different square_size
            continue
        for f in flags:
            setattr(tile_dict[pos], f, True)
        if "start" in flags: start_tile = pos
        if "end" in flags: end_tile = pos
    tile_dict[start_tile].gCost = 0
    open_list.append(start_tile)

def override_preset(preset):
    data = {}
    for (x, y), t in tile_dict.items():
        flags = [f for f in types if getattr(t, f, False)]
        if flags:
            data[f"{x},{y}"] = flags
    preset_file[preset] = data          # replace, not append
    with open("presets.json", "w", encoding="utf-8") as f:
        json.dump(preset_file, f, indent=4)



def christmas_mode(christmas):
    if christmas:
        preset_names = ("The Fine\nLine", "Ambush", "Jack Frost", "Load_1", "Load_2", "Load_3")
        array_names = ("Start", "Clear", "Motivation", "Weak Ice", "End", "Obstacle", "Ice", "Krampus")
        pg.display.set_icon(christmas_mode_image)
    else:
        preset_names = ("Over the\nHill", "Something wicked\nthis way\ncomes", "Avatar", "Load_1", "Load_2", "Load_3")
        array_names = ("Start", "Clear", "Pathway", "Mountain", "End", "Obstacle", "River", "Evil")
        pg.display.set_icon(icon)
    return (array_names, preset_names)

def set_array_names(butt_array, names):
    for butt, name in zip(butt_array.buttons, names):
        butt.string = name
        butt.text = butt.font.render(name, True, butt.textColour)
        butt.textRect = butt.text.get_rect(center=butt.textRect.center)

# this doesn't work, look at the mess that came before the REAL reset
# def reset_progress():
#     for t in tile_dict:
#         cur_tile = tile_dict[t]
#         cur_tile.explored = False
#         cur_tile.path = False
#         if not (cur_tile.start or cur_tile.end):
#             cur_tile.hCost = 0
#             cur_tile.gCost = float("inf")
#             cur_tile.parent = None

def reset():
    override_preset("temp")
    choose_preset("temp")

#for elliott, it's "Out Of Bounds"
def oob(tile):
    if tile not in tile_dict:
        return True
    return False

if __name__ == "__main__":
    main()

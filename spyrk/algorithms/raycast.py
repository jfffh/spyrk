import math
from typing import Callable
from ..systems.tilemap import Tilemap
from ..core.custom_types import *

#line intersection checker
class IntersectionChecker:
    #output -> bool, (line intersection, line intersection distance)
    def __call__(self, start_position:vector2, end_position:vector2, tile_position:vector2, tilemap:Tilemap):
        pass

#line raycasting using DDA
def raycast_line(start_position:vector2, end_position:vector2, tilemap:Tilemap, tile_size:vector2, intersection_checker:Callable) -> vector2|None:
    start_tile = (start_position[0] // tile_size[0], start_position[1] // tile_size[1])
    end_tile = (end_position[0] // tile_size[0], end_position[1] // tile_size[1])

    dx = end_tile[0] - start_tile[0]
    dy = end_tile[1] - start_tile[1]

    if abs(dx) > abs(dy):
        steps = abs(dx)
    else:
        steps = abs(dy)
    
    steps = max(steps, 1)

    x_increment = dx / steps
    y_increment = dy / steps

    tile_x, tile_y = start_tile

    intersection = None
    intersection_distance_to_start = float("inf")

    for i in range(int(steps) + 1):
        tile = (round(tile_x), round(tile_y))
        for offset in [(0, 0), (-1, 0), (1, 0), (0, 1), (0, -1)]:
            tile_to_check = (tile[0] + offset[0], tile[1] + offset[1])

            collision, line_intersection_data = intersection_checker(start_position, end_position, tile_to_check, tilemap)

            if collision:
                if line_intersection_data[1] < intersection_distance_to_start:
                    intersection, intersection_distance_to_start = line_intersection_data
                    
        if intersection != None:
            return intersection

        tile_x += x_increment
        tile_y += y_increment
    
    return intersection
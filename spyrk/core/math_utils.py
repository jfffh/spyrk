import math
import random
import shapely
from .custom_types import *

#math utilities
def interpolate(value:int|float, target_value:int|float, interpolation_factor:float, delta_time:seconds):
    return value + (target_value - value) * interpolation_factor * delta_time * 1000

MAX_RADIANS = math.pi * 2

def get_shortest_distance_in_radians(start_radians:radians, target_radians:radians) -> radians:
    difference = (target_radians - start_radians) % MAX_RADIANS
    return 2 * difference % MAX_RADIANS - difference

def get_tile_position(position:vector2, tile_size:vector2) -> vector2:
    return (position[0] // tile_size[0], position[1] // tile_size[1])

def randint(a:int, b:int):
    if a == b:
        return a
    else:
        if b > a:
            return random.randint(a, b)
        else:
            return random.randint(b, a)

def manhattan_distance(point_a:vector2, point_b:vector2):
    return abs(point_a[0] - point_b[0]) + abs(point_a[1] - point_b[1])

def determine_line_intersection(point_a:vector2, point_b:vector2, point_c:vector2, point_d:vector2):
    line_1 = shapely.LineString([point_a, point_b])
    line_2 = shapely.LineString([point_c, point_d])
    intersections = line_1.intersection(line_2).coords
    if len(intersections) > 0:
        return True, tuple(intersections[0])
    else:
        return False, None
import pygame
import math
from typing import Callable
from .custom_types import *
from pygame.math import lerp
from .math_utils import interpolate

class _TransformCache:
    def __init__(self):
        self.cache = {}

    def cache_surface(self, surface_id:int, surface:pygame.Surface, x_flip:bool, y_flip:bool, rotation:degrees, scale:int|float|vector2, alpha:int):
        if surface_id in self.cache:
            self.cache[surface_id][(x_flip, y_flip, rotation, scale, alpha)] = surface
        else:
            self.cache[surface_id] = {(x_flip, y_flip, rotation, scale, alpha):surface}

    def get_cache_for_surface(self, surface_id:int, x_flip:bool, y_flip:bool, rotation:degrees, scale:int|float|vector2, alpha:int):
        if surface_id in self.cache:
            key = (x_flip, y_flip, rotation, scale, alpha)
            if key in self.cache[surface_id]:
                return self.cache[surface_id][key]
            else:
                return None
        else:
            return None
        
_TRANSFORM_CACHE = _TransformCache()

#for transforming surface
def transform_surface(surface:pygame.Surface, x_flip:bool = False, y_flip:bool = False, rotation:degrees = 0, scale:int|float|vector2 = 1, alpha:int = 255, copy:bool = True, cache:bool = False):
    rotation = round(rotation) % 360
    if rotation < 0:
        rotation += 360

    if cache:
        surface_id = id(surface)
        cached_surface = _TRANSFORM_CACHE.get_cache_for_surface(surface_id, x_flip, y_flip, rotation, scale, alpha)
        if cached_surface != None:
            return cached_surface

    copy_transform_done = False
    if x_flip or y_flip:
        surface = pygame.transform.flip(surface, x_flip, y_flip)
        copy_transform_done = True

    if rotation != 0:
        surface = pygame.transform.rotate(surface, rotation)
        copy_transform_done = True

    if scale != 1:
        if type(scale) == tuple:
            surface = pygame.transform.scale(surface, scale)
        else:
            surface = pygame.transform.scale(surface, (surface.width * scale, surface.height * scale))
        copy_transform_done = True
    
    if copy_transform_done == False and copy:
        surface = surface.copy()
        
    surface.set_alpha(alpha)

    if cache:
        _TRANSFORM_CACHE.cache_surface(surface_id, surface, x_flip, y_flip, rotation, scale, alpha)
        
    return surface

#for storing surface transform settings
class RenderingTransforms:
    def __init__(self):
        self.x_flip:bool = False
        self.y_flip:bool = False
        self._rotation:degrees = 0
        self._rotation_radians:radians = 0
        self.scale:int|float|vector2 = 1
        self.alpha:int = 255

    @property
    def rotation_degrees(self):
        return self._rotation
    
    @rotation_degrees.setter
    def rotation_degrees(self, degrees:degrees):
        self._rotation = degrees
        self._rotation_radians = math.radians(degrees)
    
    @property
    def rotation_radians(self):
        return self._rotation_radians
    
    @rotation_radians.setter
    def rotation_radians(self, radians:radians):
        self._rotation_radians = radians
        self._rotation = -math.degrees(radians)

    def transform_surface(self, surface:pygame.Surface, copy:bool = True, cache:bool = False):
        return transform_surface(surface, self.x_flip, self.y_flip, self._rotation, self.scale, self.alpha, copy, cache)

#for converting hex code to rgb colors
def convert_hex_color_to_rgb(hex_color:hex_color) -> color:
    hex_color = hex_color.removeprefix('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

#line funcs
def line_func(x:float):
    return 1 - x

def light_line_func(x:float):
    return -math.pow(x, 3) + 1

#for generating gradient circles
def generate_gradient_circle(radius:int|float, color:color, line_func:Callable = line_func):
    surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    if len(color) == 3:
        for j in range(radius):
            factor = line_func((radius - j) / radius)
            pygame.draw.circle(surface, (color[0] * factor, color[1] * factor, color[2] * factor), (radius, radius), radius - j)
    elif len(color) == 4:
        for j in range(radius):
            factor = line_func((radius - j) / radius)
            pygame.draw.circle(surface, (color[0] * factor, color[1] * factor, color[2] * factor, color[3] * factor), (radius, radius), radius - j)
    return surface

#for generating 3 point bezier curves
def generate_bezier_curve(start:vector2, end:vector2, control:vector2, increments:float = 0.1):
    points = []
    for i in range(round(1 / increments)):
        lerp_value = i * increments
        point_a = (lerp(start[0], control[0], lerp_value), lerp(start[1], control[1], lerp_value))
        point_b = (lerp(control[0], end[0], lerp_value), lerp(control[1], end[1], lerp_value))
        points.append((lerp(point_a[0], point_b[0], lerp_value), lerp(point_a[1], point_b[1], lerp_value)))
    return points

#for drawing pies
class Pie:
    def __init__(self, radius:int|float, start_angle:degrees, interpolation:float):
        self.radius = radius
        self.start_angle = start_angle

        self.angle = 0
        self.target_angle = 0

        self.circle_points = []
        for i in range(360):
            self.circle_points.append((math.cos(math.radians(-start_angle - i)) * radius, math.sin(math.radians(-start_angle - i)) * radius))

        self.interpolation = interpolation
        
    def set_angle(self, angle:degrees):
        self.angle = angle

    def draw(self, surface:pygame.Surface, center:vector2, fill_color:color, colorkey:color):
        pygame.draw.circle(surface, fill_color, center, self.radius)
        if round(self.angle) % 360 > 0:
            circle_points = [(center[0] + point[0], center[1] + point[1]) for point in self.circle_points[0:round(self.angle) % 360]]             
            circle_points.insert(0, center)
            circle_points.append(center)
            pygame.draw.polygon(surface, colorkey, circle_points)

    def set_target_angle(self, target_angle:degrees):
        self.target_angle = target_angle

    def update(self, delta_time:seconds):
        self.angle = interpolate(self.angle, self.target_angle, self.interpolation, delta_time)

#for flattening the color of a surface
def flatten_surface_color(surface:pygame.Surface, color:color):
    flattened_surface = pygame.Surface(surface.size, pygame.SRCALPHA)
    mask = pygame.mask.from_surface(surface)
    mask.to_surface(flattened_surface, setcolor=color, unsetcolor=(0,0,0,0))
    return flattened_surface

#for getting a surface that encapsulates a series of points
def from_points_to_surface(points:list[vector2], padding:int):
    min_x = min(points, key=lambda point:point[0])[0]
    max_x = max(points, key=lambda point:point[0])[0]
    min_y = min(points, key=lambda point:point[1])[1]
    max_y = max(points, key=lambda point:point[1])[1]

    width = (max_x - min_x) + padding * 2
    height = (max_y - min_y) + padding * 2

    return pygame.Surface((width, height), pygame.SRCALPHA), pygame.FRect(min_x - padding, min_y - padding, width, height)

#create a surface with a pattern
def generate_patterned_surface(output_surface_size:vector2, pattern_surface:pygame.Surface):
    pattern_width, pattern_height = pattern_surface.size

    output_surface = pygame.Surface(output_surface_size, pygame.SRCALPHA)
    for x in range(int(output_surface_size[0] // pattern_width) + 1):
        for y in range(int(output_surface_size[1] // pattern_height) + 1):
            output_surface.blit(pattern_surface, (x * pattern_width, y * pattern_height))
    
    return output_surface
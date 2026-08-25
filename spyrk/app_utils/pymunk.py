import pygame
import pymunk
import copy
import uuid
from typing import Any, Callable
from ..systems import entities
from ..core.custom_types import *
from ..core.sprite import Spritesheet
from ..core.globals import Globals
from ..core.file_handling import read_json
from ..systems import tile_objects
from ..systems import game_objects
from ..systems import basic_components

#body component
class BodyComponent(basic_components.PositionComponent):
    def __init__(self, body:pymunk.Body):
        self.body = body
        super().__init__(self.body.position)
        self._velocity = pygame.Vector2(self.body.velocity.x, self.body.velocity.y)
        self.angle = self.body.angle
        self.angular_velocity = self.body.angular_velocity
        self.register()

    @property
    def velocity(self):
        return self._velocity
    
    @velocity.setter
    def velocity(self, velocity:vector2):
        self._velocity.xy = velocity

    @property
    def velocity_x(self):
        return self._velocity.x
    
    @velocity_x.setter
    def velocity_x(self, velocity_x:float):
        self._velocity.x = velocity_x

    @property
    def velocity_y(self):
        return self._velocity.y
    
    @velocity_y.setter
    def velocity_y(self, velocity_y:float):
        self._velocity.y = velocity_y

    def pull(self):
        self.position.xy = self.body.position
        self.velocity.xy = (self.body.velocity.x, self.body.velocity.y)
        self.angle = self.body.angle
        self.angular_velocity = self.body.angular_velocity
    
    def push(self):
        self.body.position = tuple(self.position)
        self.body.velocity = tuple(self.velocity)
        self.body.angle = self.angle
        self.body.angular_velocity = self.angular_velocity

    def pre_update(self):
        self.pull()

    def post_update(self):
        self.push()

#body component properties mixin
class BodyComponentMixin:
    @property
    def x(self):
        return self.body_component.x
    
    @x.setter
    def x(self, x:int|float):
        self.body_component.x = x

    @property
    def y(self):
        return self.body_component.y
    
    @y.setter
    def y(self, y:int|float):
        self.body_component.y = y

    @property
    def position(self):
        return self.body_component.position
    
    @position.setter
    def position(self, position:vector2):
        self.body_component.position = position

    @property
    def angle(self):
        return self.body_component.angle
    
    @angle.setter
    def angle(self, angle:radians):
        self.body_component.angle = angle

    @property
    def velocity_x(self):
        return self.body_component.velocity_x
    
    @velocity_x.setter
    def velocity_x(self, velocity_x:int|float):
        self.body_component.velocity_x = velocity_x

    @property
    def velocity_y(self):
        return self.body_component.velocity_y
    
    @velocity_y.setter
    def velocity_y(self, velocity_y:int|float):
        self.body_component.velocity_y = velocity_y

    @property
    def velocity(self):
        return self.body_component.velocity
    
    @velocity.setter
    def velocity(self, velocity:vector2):
        self.body_component.velocity = velocity

    @property
    def angular_velocity(self):
        return self.body_component.angular_velocity
    
    @angular_velocity.setter
    def angular_velocity(self, velocity:radians):
        self.body_component.angular_velocity = velocity

#pymunk entity -> regular entity class with modifications for use with pymunk
class PymunkEntity(BodyComponentMixin, entities.Entity):
    def __init__(self, position:vector2, type:str, globals:Globals, spritesheet:Spritesheet, layer:int|str, body_type:pymunk.body._BodyType = pymunk.Body.DYNAMIC):
        game_objects.GameObject.__init__(self, globals)

        self.body = create_body(position, body_type)
        self.body.data["self"] = self

        self.body_component = BodyComponent(self.body)

        self.type = type

        self.spritesheet = spritesheet
        self.animation = None
        self.layer = layer
        self.animation_time = 0
    
        self.shapes:list[pymunk.Shape] = []
        self._shape_filter = pymunk.ShapeFilter(group=id(self))

        self.other_bodies:list[pymunk.Body] = []

        self.globals.space.add(self.body)

    def add_shape(self, shape:pymunk.Shape):
        shape.filter = self.shape_filter
        self.shapes.append(shape)
        self.globals.space.add(shape)

    def remove_shape(self, shape:pymunk.Shape):
        self.shapes.remove(shape)
        self.globals.space.remove(shape)

    @property
    def shape_filter(self):
        return self._shape_filter

    @shape_filter.setter
    def shape_filter(self, shape_filter:pymunk.ShapeFilter):
        self._shape_filter = shape_filter
        for shape in self.shapes:
            shape.filter = self.shape_filter

    def readd_to_space(self):
        self.globals.space.add(*self.all_bodies)
        self.globals.space.add(*self.shapes)

    def remove_from_space(self):
        try:
            self.globals.space.remove(*self.all_bodies)
        except AssertionError:
            pass
        try:
            self.globals.space.remove(*self.shapes)
        except AssertionError:
            pass

    @property
    def all_bodies(self):
        return [self.body, *self.other_bodies]

    def clean_up(self):
        self.remove_from_space()
        return super().clean_up()

#shape creation utils
def create_circle_shape(body:pymunk.Body|None, radius:float, offset:vector2 = (0, 0), density:int|float = 1, collision_type:int = 0, sensor:bool = False) -> pymunk.Circle:
    circle = pymunk.Circle(body, radius, offset)
    circle.density = density
    circle.collision_type = collision_type
    circle.sensor = sensor
    return circle

def create_polygon_shape(body:pymunk.Body|None, vertices:list[vector2], radius:int|float = 0, density:int|float = 1, center:vector2|None = None, collision_type:int = 0, sensor:bool = False) -> pymunk.Poly:
    if center != None:
        vertices = [(vertex[0] - center[0], vertex[1] - center[1]) for vertex in vertices]
    polygon = pymunk.Poly(body, vertices, radius=radius)
    polygon.density = density
    polygon.collision_type = collision_type
    polygon.sensor = sensor
    return polygon

def create_segment_shape(body:pymunk.Body|None, point_a:vector2, point_b:vector2, radius:int, density:int|float = 1, center:vector2|None = None, collision_type:int = 0, sensor:bool = False) -> pymunk.Segment:
    if center != None:
        point_a = (point_a[0] - center[0], point_a[1] - center[1])
        point_b = (point_b[0] - center[0], point_b[1] - center[1])
    segment = pymunk.Segment(body, point_a, point_b, radius)
    segment.density = density
    segment.collision_type = collision_type
    segment.sensor = sensor
    return segment

#for handling the shapes bound to tiles
class StaticShapeTilemap:
    def __init__(self, space:pymunk.Space, tile_size:vector2):
        self.tiles = {}
        self.space = space
        self.tile_size = tile_size
        self.tile_center = (self.tile_size[0] / 2, self.tile_size[1] / 2)

    def add_shapes_to_tile(self, tile_position:vector2, shapes:pymunk.Shape|list[pymunk.Shape]):
        if not tile_position in self.tiles:
            body = create_body((tile_position[0] * self.tile_size[0] + self.tile_center[0], tile_position[1] * self.tile_size[1] + self.tile_center[1]), pymunk.Body.STATIC)
            self.tiles[tile_position] = {"body":body, "shapes":[]}
            self.space.add(body)

        if type(shapes) == list:
            for shape in shapes:
                shape.body = self.tiles[tile_position]["body"]
                self.space.add(shape)
                self.tiles[tile_position]["shapes"].append(shape)
        else:
            shapes.body = self.tiles[tile_position]["body"]
            self.space.add(shapes)
            self.tiles[tile_position]["shapes"].append(shapes)

    def delete_tile(self, tile_position:vector2):
        for shape in self.tiles[tile_position]["shapes"]:
            self.space.remove(shape)
        self.space.remove(self.tiles[tile_position]["body"])
        del self.tiles[tile_position]
    
    def remove_shapes_from_tile(self, tile_position:vector2, shapes:list[pymunk.Shape]):
        if tile_position in self.tiles:
            for shape in shapes:
                self.tiles[tile_position]["shapes"].remove(shape)
                self.space.remove(shape)
            if len(self.tiles[tile_position]["shapes"]) == 0:
                self.space.remove(self.tiles[tile_position]["body"])
                del self.tiles[tile_position]
        
    def delete_all_tiles(self):
        for tile in self.tiles.values():
            for shape in tile["shapes"]:
                self.space.remove(shape)
            self.space.remove(tile["body"])
        self.tiles.clear()

    def set_shape_filter_for_all_tiles(self, filter:pymunk.ShapeFilter):
        for tile in self.tiles.values():
            for shape in tile["shapes"]:
                shape.filter = filter

    def check_for_shapes_at_tile(self, tile_position:vector2):
        return tile_position in self.tiles

    def __str__(self):
        return f"tiles: {self.tiles}, tile_size: {self.tile_size}, tile_center: {self.tile_center}"
    
    def __repr__(self):
        return f"tiles: {self.tiles}, tile_size: {self.tile_size}, tile_center: {self.tile_center}"

    def clear(self):
        for tile in self.tiles.values():
            self.space.remove(tile["body"])
            self.space.remove(*tile["shapes"])
        self.tiles.clear()

    def add_data_to_body(self, tile_position:vector2, key:str, data:Any):
        if "data" in self.tiles[tile_position]["body"].__dict__:
            self.tiles[tile_position]["body"].data[key] = data
        else:
            self.tiles[tile_position]["body"].data = {key:data}

    def clear_data_from_body(self, tile_position:vector2):
        if "data" in self.tiles[tile_position]["body"].__dict__:
            del self.tiles[tile_position]["body"].data

#for storing the shapes that a tile should have
class TileShapeIndex:
    def __init__(self):
        self.tile_shapes = {}

    def add_shape_for_tile(self, tile:str|int, shape:pymunk.Shape):
        if tile in self.tile_shapes:
            self.tile_shapes[tile].append(shape)
        else:
            self.tile_shapes[tile] = [shape]

    def get_shapes_for_tile(self, tile:str|int, copy_shapes:bool = False):
        if copy_shapes:
            return copy.deepcopy(self.tile_shapes.get(tile, []))
        else:
            return self.tile_shapes.get(tile, [])
    
    def __getitem__(self, tile:str|int):
        return self.tile_shapes.get(tile, [])
    
    def __setitem__(self, tile:str|int, shapes:list[pymunk.Shape]):
        self.tile_shapes[tile] = shapes

    def __str__(self):
        return str(self.tile_shapes)
    
    def __repr__(self):
        return str(self.tile_shapes)
    
def bloat_shape(vertices:list[vector2], bloat:float):
    center_x, center_y = 0, 0
    for vertex in vertices:
        center_x += vertex[0]; center_y += vertex[1]
    center_x /= len(vertices); center_y /= len(vertices)

    new_vertices = []
    for vertex in vertices:
        if vertex[0] < center_x:
            vertex = (vertex[0] - bloat, vertex[1])
        elif vertex[0] > center_x:
            vertex = (vertex[0] + bloat, vertex[1])
        if vertex[1] < center_y:
            vertex = (vertex[0], vertex[1] - bloat)
        elif vertex[1] > center_y:
            vertex = (vertex[0], vertex[1] + bloat)
        new_vertices.append(vertex)
    return new_vertices

#for loading in tile_shape_index's from json files
#for formatting in json files->
#[
#    {
#        "tile":tile id (int),
#        "shapes":[
#            {
#                "shape":"polygon",
#                "vertices":[...],
#                "radius":1,
#                "center":[...],
#                parameters should be specified by their argument
#            }
#            ...
#        ]
#    }
#]
def load_tile_shape_indexes_from_jsons(files:dict[str:str], bloat:float = 0):
    tile_shape_indexes = {}
    for tile_shape_index_name, file in files.items():
        tiles = read_json(file)
        new_tile_shape_index = TileShapeIndex()
        for tile in tiles:
            for shape in tile["shapes"]:
                shape["vertices"] = bloat_shape(shape["vertices"], bloat)
                if shape["shape"] == "polygon":
                    del shape["shape"]
                    new_tile_shape_index.add_shape_for_tile(tile["tile"], create_polygon_shape(None, **shape))
                elif shape["shape"] == "circle":
                    del shape["shape"]
                    new_tile_shape_index.add_shape_for_tile(tile["tile"], create_circle_shape(None, **shape))
        tile_shape_indexes[tile_shape_index_name] = new_tile_shape_index
    return tile_shape_indexes

#pymunk tile object -> regular tile object class with modifications for use with pymunk
class PymunkTileObject(BodyComponentMixin, tile_objects.TileObject):    
    def __init__(self, tile_position:vector2, tile_size:vector2, type:str, globals:Globals, layer:str|int|None = None, body_type:pymunk.body._BodyType = pymunk.Body.STATIC):
        game_objects.GameObject.__init__(self, globals)

        self.tile_x, self.tile_y = tile_position
        self.tile_size = tile_size
        self.tile_center = (tile_size[0] / 2, tile_size[1] / 2)

        self.body = create_body((self.tile_x * self.tile_size[0] + self.tile_center[0], self.tile_y * self.tile_size[1] + self.tile_center[1]), body_type)
        self.body.data["self"] = self
        
        self.body_component = BodyComponent(self.body)

        self.type = type        
        self.layer = layer

        self.shapes:list[pymunk.Shape] = []
        self.other_bodies:list[pymunk.Body] = []

        self.globals.space.add(self.body)

    def add_shape(self, shape:pymunk.Shape):
        self.shapes.append(shape)
        self.globals.space.add(shape)

    def clean_up_self(self):
        self.globals.space.remove(*self.shapes)
        self.globals.space.remove(*self.all_bodies)

    @property
    def all_bodies(self):
        return [self.body, *self.other_bodies]
    
#utility for creating bodies at a position
def create_body(position:vector2, body_type:pymunk.body._BodyType = pymunk.Body.DYNAMIC):
    body = pymunk.Body(body_type=body_type)
    body.position = position
    body.data = {}
    return body

RAYCAST_SHAPE_FILTER = pymunk.ShapeFilter()

#for raycasting, assuming there is no shape filter. returns the point where the raycast failed.
def quick_raycast(space:pymunk.Space, start:vector2, end:vector2, raycast_test:Callable, **data):
    def sort_key(input):
        return input.alpha
    
    query_data = space.segment_query(start, end, 2, RAYCAST_SHAPE_FILTER)

    query_data.sort(key=sort_key)

    for query in query_data:
        if raycast_test(query, data):
            return query.point

    return end

#for vision raycasting, assuming there is no shape filter. returns true is the target is visible.
def quick_vision_raycast(space:pymunk.Space, start:vector2, end:vector2, raycast_test:Callable, **data):
    query_data = space.segment_query(start, end, 2, RAYCAST_SHAPE_FILTER)

    query_data.sort(key=lambda input:input.alpha)

    for query in query_data:
        if raycast_test(query, data):
            return False

    return True
import pygame
import math
import uuid
from abc import ABC, abstractmethod
from ..core.custom_types import *
from ..core import rendering, sprite
from ..core import globals
from ..systems import game_objects, basic_components

#a tiled object, essentially a stationary entity
class TileObject(game_objects.GameObject, basic_components.PositionComponentMixin):
    def __init__(self, tile_position:vector2, tile_size:vector2, type:str, globals:globals.Globals, layer:str|int|None = None):
        super().__init__(globals)

        self.tile_x, self.tile_y = tile_position
        self.tile_size = tile_size
        self.tile_center = (tile_size[0] / 2, tile_size[1] / 2)
        
        self.position_component = basic_components.PositionComponent((tile_position[0] * self.tile_size[0] + self.tile_center[0], tile_position[1] * self.tile_size[1] + self.tile_center[1]))

        self.type = type        
        self.layer = layer

    @property
    def tile_position(self):
        return (self.tile_x, self.tile_y)

    @tile_position.setter
    def tile_position(self, position:vector2):
        self.tile_x, self.tile_y = position
        self.position_component.position = (position[0] * self.tile_size[0] + self.tile_center[0], position[1] * self.tile_size[1] + self.tile_center[1])

    @abstractmethod
    def update_self(self):
        pass

    @abstractmethod
    def draw(self, target:pygame.Surface|rendering.BlitBuffer, camera:vector2 = (0, 0)):
        pass

    def __str__(self):
        return f"position: {self.position}, tile_position: {self.tile_position}"
    
    def __repr__(self):
        return f"position: {self.position}, tile_position: {self.tile_position}"

#for handling groups of tile objects, supports offscreen culling for rendering.
class TileObjectsGroup:
    __slots__ = ("tile_objects_by_position", "tile_objects_by_id")
    def __init__(self):
        self.tile_objects_by_position = {}
        self.tile_objects_by_id = {}

    def add_tile_object(self, tile_object:TileObject|object):
        self.tile_objects_by_position[tile_object.tile_position] = tile_object
        self.tile_objects_by_id[tile_object.uuid] = tile_object

    def delete_tile_object_at_position(self, tile_position:vector2):
        tile_object = self.tile_objects_by_position[tile_position]
        del self.tile_objects_by_position[tile_position]
        del self.tile_objects_by_id[tile_object.uuid]

    def delete_tile_object(self, tile_object:TileObject):
        del self.tile_objects_by_position[tile_object.tile_position]
        del self.tile_objects_by_id[tile_object.uuid]

    def update_tile_objects(self, cull_deleted_objects:bool = True):
        tile_objects_to_delete = []
        for tile_object in self.tile_objects_by_id.values():
            tile_object.update()
            if tile_object.delete:
                tile_objects_to_delete.append(tile_object)
        
        if cull_deleted_objects:
            for tile_object in tile_objects_to_delete:
                self.delete_tile_object(tile_object)
        
    def __str__(self):
        return f"tile_objects: {self.tile_objects}"
    
    def __repr__(self):
        return f"tile_objects: {self.tile_objects}"

    def draw_tile_objects(self, target:pygame.Surface|rendering.BlitBuffer, layer:str, camera:vector2 = (0, 0)):
        for tile_object in self.tile_objects_by_position.values():
            if tile_object.layer == layer:
                tile_object.draw(target, camera)

    def draw_tile_objects_with_culling(self, tile_size:vector2, target:pygame.Surface|rendering.BlitBuffer, target_size:vector2, layer:str, camera:vector2 = (0, 0), padding:int = 1):
        start_x = (camera[0] // tile_size[0]) - padding + 1
        start_y = (camera[1] // tile_size[1]) - padding + 1

        width = (target_size[0] // tile_size[0]) + padding * 2 - 1
        height = (target_size[1] // tile_size[1]) + padding * 2 - 1

        for xi in range(width):
            for yi in range(height):
                tile_position = (start_x + xi, start_y + yi)
                if tile_position in self.tile_objects_by_position:
                    tile_object = self.tile_objects_by_position[tile_position]
                    if tile_object.layer == layer:
                        self.tile_objects_by_position[tile_position].draw(target, camera)
    
    def clear(self):
        for tile_object in self.tile_objects_by_id.values():
            tile_object.kill()
        self.tile_objects_by_id.clear()
        self.tile_objects_by_position.clear()

    def get_tile_object_at_position(self, tile_position:vector2):
        return self.tile_objects_by_position.get(tile_position)

    def get_tile_object_with_id(self, uuid:int):
        return self.tile_objects_by_id.get(uuid)
    
    def check_for_tile_object_at_position(self, tile_position:vector2):
        return tile_position in self.tile_objects_by_position
    
    def check_for_tile_object_with_id(self, uuid:int):
        return uuid in self.tile_objects_by_id
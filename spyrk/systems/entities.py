import pygame
import uuid
from abc import ABC, abstractmethod
from ..core import rendering, sprite, globals
from ..core.custom_types import *
from ..systems import game_objects
from ..systems import basic_components

#basic entity class
class Entity(game_objects.GameObject, basic_components.PositionComponentMixin):
    def __init__(self, position:vector2, type:str, globals:globals.Globals, spritesheet:sprite.Spritesheet|None, layer:int|str):
        super().__init__(globals)
        self.position_component = basic_components.PositionComponent(position)

        self.type = type

        self.spritesheet = spritesheet
        self.animation = None
        self.animation_time = 0
        self.layer = layer
    
    @abstractmethod
    def update_self(self):
        pass

    @abstractmethod
    def draw(self, target:pygame.Surface|rendering.BlitBuffer, camera:vector2 = (0, 0)):
        pass

    @abstractmethod
    def draw_update(self):
        pass

    def update_animation(self):
        self.animation_time += 1000 * self.globals.delta_time

    def move(self):
        pass

    def set_animation(self, animation:str, reset_animation:bool = False):
        self.animation = animation
        if reset_animation:
            self.animation_time = 0
    
    def __str__(self):
        return f"position: {self.position}, type: {self.type}, id: {self.uuid}, animation: {self.animation}, animation_time: {self.animation_time}, layer: {self.layer}"
    
    def __repr__(self):
        return f"position: {self.position}, type: {self.type}, id: {self.uuid}, animation: {self.animation}, animation_time: {self.animation_time}, layer: {self.layer}"

#for handling groups of entities
class EntityGroup:
    __slots__ = ("entities")
    def __init__(self):
        self.entities = {}
    
    def add_entity(self, entity:Entity):
        self.entities[entity.uuid] = entity

    def get_entity_with_id(self, uuid:int):
        return self.entities.get(uuid)
    
    def delete_entity(self, entity:Entity):
        del self.entities[entity.uuid]

    def delete_entity_by_id(self, uuid:int):
        del self.entities[uuid]

    def update_entities(self, cull_deleted_entities:bool = True):
        entities_to_delete = []
        for entity in self.entities.values():
            if not entity.delete:
                entity.update()
            if entity.delete:
                entities_to_delete.append(entity)
        
        if cull_deleted_entities:
            for entity in entities_to_delete:
                self.delete_entity(entity)

    def draw_entities(self, target:pygame.Surface|rendering.BlitBuffer, camera:vector2 = (0, 0), do_draw_update:bool = True):
        for entity in self.entities.values():
            if do_draw_update:
                entity.draw_update()
            entity.draw(target, camera)

    def __str__(self):
        return str(self.entities)
    
    def __repr__(self):
        return str(self.entities)
    
    def check_for_entity_with_id(self, id:int):
        return id in self.entities
    
    def clear(self):
        for entity in self.entities.values():
            entity.clean_up()
        self.entities.clear()
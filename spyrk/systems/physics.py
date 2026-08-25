import pygame
import math
from typing import Callable
from ..core.custom_types import *
from .game_objects import Component
from .basic_components import PositionComponent

class physics_component(PositionComponent):
    def __init__(self, position:vector2, rect:pygame.FRect, friction:float):
        self._position = pygame.Vector2(position)

        self.rect = rect
        self.rect.center = self._position
        self.friction = friction

        self._velocity = pygame.Vector2(0, 0)

        self.register()

    @property
    def position(self):
        return self._position
    
    @position.setter
    def position(self, position:vector2):
        self._position.xy = position
        self.rect.center = position
    
    @property
    def x(self):
        return self._position.x
    
    @x.setter
    def x(self, x:float):
        self._position.x = x
        self.rect.centerx = x

    @property
    def y(self):
        return self._position.y
    
    @y.setter
    def y(self, y:float):
        self._position.y = y
        self.rect.centery = y

    @property
    def velocity_x(self):
        return self._velocity.x

    @velocity_x.setter
    def velocity_x(self, velocity:float):
        self._velocity.x = velocity

    @property
    def velocity_y(self):
        return self._velocity.y

    @velocity_y.setter
    def velocity_x(self, velocity:float):
        self._velocity.y = velocity

    @property
    def velocity(self):
        return self._velocity

    @velocity.setter
    def velocity(self, velocity:vector2):
        self._velocity.xy = velocity

    def update(self, x_collision_handler:Callable, y_collision_handler:Callable, delta_time:seconds, **data):
        self._velocity *= math.pow(self.friction, delta_time)
        self._position.x += self._velocity.x
        self.rect.centerx = self._position.x
        x_collision_handler(self, **data)
        self._position.y += self._velocity.y
        self.rect.centery = self._position.y
        y_collision_handler(self, **data)

class PositionComponentMixin:
    @property
    def x(self):
        return self.physics_component.x
    
    @x.setter
    def x(self, x:float):
        self.physics_component.x = x
    
    @property
    def y(self):
        return self.physics_component.y
    
    @y.setter
    def y(self, y:float):
        self.physics_component.y = y

    @property
    def position(self):
        return self.x, self.y
    
    @position.setter
    def position(self, position:vector2):
        self.physics_component.position = position

    @property
    def velocity_x(self):
        return self.physics_component.velocity_x

    @velocity_x.setter
    def velocity_x(self, velocity:float):
        self.physics_component.velocity_x = velocity

    @property
    def velocity_y(self):
        return self.physics_component.velocity_y
    
    @velocity_y.setter
    def velocity_y(self, velocity:float):
        self.physics_component.velocity_y = velocity

    @property
    def velocity(self):
        return self.physics_component.velocity

    @velocity.setter
    def velocity(self, velocity:vector2):
        self.physics_component.velocity = velocity

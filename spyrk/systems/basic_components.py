import pygame
from .game_objects import Component
from ..core.custom_types import *

#position component
class PositionComponent(Component):
    def __init__(self, position:vector2):
        self._position = pygame.Vector2(position)

    @property
    def position(self):
        return self._position
    
    @position.setter
    def position(self, position:vector2):
        self._position.xy = position
    
    @property
    def x(self):
        return self._position.x
    
    @x.setter
    def x(self, x:float):
        self._position.x = x

    @property
    def y(self):
        return self._position.y
    
    @y.setter
    def y(self, y:float):
        self._position.y = y

#mixin giving position component's properties
class PositionComponentMixin:
    @property
    def x(self):
        return self.position_component.x
    
    @x.setter
    def x(self, x:float):
        self.position_component.x = x
    
    @property
    def y(self):
        return self.position_component.y
    
    @y.setter
    def y(self, y:float):
        self.position_component.y = y

    @property
    def position(self):
        return self.x, self.y
    
    @position.setter
    def position(self, position:vector2):
        self.position_component.position = position

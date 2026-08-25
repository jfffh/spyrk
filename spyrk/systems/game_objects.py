import pygame
import uuid
import inspect
from typing import Any
from abc import ABC, abstractmethod
from ..core import rendering, globals
from ..core.custom_types import *

#component base class
class Component(ABC):
    def __init__(self):
        self.components:dict[str:list[Component]] = {}

    def pre_update(self):
        pass

    def post_update(self):
        pass

    def clean_up(self):
        pass

    def register(self):
        locals = inspect.currentframe().f_back.f_back.f_locals
        parent_object = locals["self"]
        parent_object.register_component(self)

    def register_component(self, component:"Component"):
        qualname = component.__class__.__qualname__
        if qualname in self.components:
            self.components[qualname].append(component)
        else:
            self.components[qualname] = [component]

    def clean_up_components(self):
        for component_group in self.components.values():
            for component in component_group:
                component.clean_up()

    def pre_update_components(self):
        for component_group in self.components.values():
            for component in component_group:
                component.pre_update()

    def post_update_components(self):
        for component_group in self.components.values():
            for component in component_group:
                component.post_update()

#game object base class
class GameObject(ABC):
    def __init__(self, globals:globals.Globals):
        self.globals = globals

        self.uuid = uuid.uuid4().int

        self.delete = False
        self.components:dict[str:list[Component]] = {}
    
    @staticmethod
    def instance(position:vector2, globals:globals.Globals):
        pass

    def update(self):
        for component_group in self.components.values():
            for component in component_group:
                component.pre_update()
        self.update_self()
        for component_group in self.components.values():
            for component in component_group:
                component.post_update()
    
    @abstractmethod
    def update_self(self):
        pass

    @abstractmethod
    def draw(self, target:pygame.Surface|rendering.BlitBuffer, camera:vector2 = (0, 0)):
        pass

    def kill(self):
        self.delete = True
        self.clean_up()

    def clean_up(self):
        self.clean_up_self()
        for component_group in self.components.values():
            for component in component_group:
                component.clean_up()

    def clean_up_self(self):
        pass

    def register_component(self, component:Component):
        qualname = component.__class__.__qualname__
        if qualname in self.components:
            self.components[qualname].append(component)
        else:
            self.components[qualname] = [component]
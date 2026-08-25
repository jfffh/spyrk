import pygame
from abc import ABC, abstractmethod
from ..core.custom_types import *

#an individual scene
class Scene(ABC):
    def __init__(self):
        self.change_scene = False
        self.next_scene = None
        self.next_scene_init_kwargs = {}

    @abstractmethod
    def update(self, delta_time:seconds, events:list[pygame.Event]):
        pass
    
    @abstractmethod
    def draw(self):
        pass
    
    @abstractmethod
    def stop(self):
        pass

    def change_to_next_scene(self, scene_name:str, **kwargs):
        self.change_scene = True
        self.next_scene = scene_name
        self.next_scene_init_kwargs = kwargs

#for handling, updating, and changing scenes
class SceneManager:
    __slots__ = ("screen", "scenes", "current_scene_name", "current_scene", "quit")
    def __init__(self, screen:pygame.Surface, scenes:dict[str:Scene]):
        self.screen = screen
        self.scenes = scenes
        self.current_scene_name = None
        self.current_scene = None
        self.quit = False

    def __getitem__(self, scene_name:str):
        return self.scenes[scene_name]
    
    def set_scene(self, scene_name:str, **kwargs):
        if self.current_scene != None:
            self.current_scene.stop()
        
        self.current_scene_name = scene_name
        self.current_scene:Scene = self.scenes[scene_name](self.screen, **kwargs)

    def update_scene(self, delta_time:seconds, events:list[pygame.Event]):
        self.current_scene.update(delta_time, events)

        if self.current_scene.change_scene:
            if self.current_scene.next_scene != "quit":
                self.set_scene(self.current_scene.next_scene, **self.current_scene.next_scene_init_kwargs)
            else:
                self.current_scene.stop()
                self.current_scene = None
                self.current_scene_name = None
                self.quit = True

    def draw_scene(self):
        self.current_scene.draw()

    def __str__(self):
        return f"scenes: {self.scenes.keys()}, current scene: {self.current_scene_name}"
    
    def __repr__(self):
        return f"scenes: {self.scenes.keys()}, current scene: {self.current_scene_name}"
    
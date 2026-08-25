import pygame
import math
import bisect
from typing import Callable
from copy import deepcopy
from .custom_types import *

pygame.init()

#for storing an image and its associated data
class Frame:
    __slots__ = ("surface", "duration", "offset")
    def __init__(self, surface:pygame.Surface, duration:milliseconds = float("inf"), offset:vector2 = (0, 0)):
        self.surface = surface
        self.duration = duration
        self.offset = offset

    def __str__(self):
        return f"surface: {self.surface}, duration: {self.duration} ms, offset: {self.offset}"

    def __repr__(self):
        return f"surface: {self.surface}, duration: {self.duration} ms, offset: {self.offset}"

#for storing a series of frames and their associated data
class Sprite:
    __slots__ = ("_frames", "_timeline", "total_time")
    def __init__(self, frames:list[Frame]|Frame):
        #initializing variables
        self._frames = []
        self._timeline = []
        self.total_time = 0
        
        #assigning frames
        self.frames = frames

    def get_frame(self, time:milliseconds) -> Frame:
        time = time % self.total_time
        return self._frames[bisect.bisect_right(self._timeline, time) - 1]
            
    def get_frame_hash(self, time:milliseconds) -> int:
        time = time % self.total_time
        return bisect.bisect_right(self._timeline, time)

    @property
    def frames(self) -> list[Frame]:
        return self._frames
    
    @frames.setter
    def frames(self, frames:list[Frame]|Frame):
        if type(frames) == list:
            self._frames = frames
            self._timeline = []
            time = 0
            for frame in self._frames:
                self._timeline.append(time)
                time += frame.duration
            self.total_time = time
        else:
            self._frames = [frames]
            self._timeline = [0]
            self.total_time = float("inf")

    @property
    def timeline(self) -> list[milliseconds]:
        return list(reversed(self._timeline))
    
    def __str__(self):
        return f"frames: {self.frames}, durations: {self.timeline}, total time: {self.total_time} ms"
    
    def __repr__(self):
        return f"frames: {self.frames}, durations: {self.timeline}, total time: {self.total_time} ms"
    
    def __len__(self):
        return len(self._frames)
    
    def __getitem__(self, index:int):
        return self._frames[len(self._frames) - 1 - index]

    def clone(self, surface_transform:Callable):
        clone = deepcopy(self)
        for frame in clone.frames:
            frame.surface = surface_transform(frame.surface)
        return clone

#for storing and loading sprites
class Spritesheet:
    __slots__ = ("sprites", "_spritesheet", "_sprite_size", "_width", "_height", "_x", "_y")
    def __init__(self):
        #sprites
        self.sprites = {}

        #loading variables
        self._spritesheet = None
        self._sprite_size = None
        self._width = None
        self._height = None
        self._x = None
        self._y = None

    def add_sprite(self, name:str|int, sprite:Sprite):
        self.sprites[name] = sprite

    def load_spritesheet(self, file:str, size:vector2):
        self._spritesheet = pygame.image.load(file)
        try:
            self._spritesheet.convert_alpha()
        except pygame.error:
            pass
        self._sprite_size = size
        self._width = self._spritesheet.width // self._sprite_size[0]
        self._height = self._spritesheet.height // self._sprite_size[1]
        self._x = 0; self._y = 0

    def set_spritesheet(self, spritesheet:pygame.Surface, size:vector2):
        self._spritesheet = spritesheet
        self._sprite_size = size
        self._width = self._spritesheet.width // self._sprite_size[0]
        self._height = self._spritesheet.height // self._sprite_size[1]
        self._x = 0; self._y = 0

    def load_sprite(self, names:str|int|list, frames:int = 1, duration:milliseconds|list[milliseconds] = float("inf"), offset:vector2 = (0, 0)):
        def increment(self):
            self._x += 1
            if self._x >= self._width:
                self._x = 0
                self._y += 1

        def add_sprite(self, names:str|int|list, sprite:Sprite):
            if type(names) == list:
                for name in names:
                    self.sprites[name] = sprite
            else:
                self.sprites[names] = sprite
        
        if frames == 1:
            surface = pygame.Surface(self._sprite_size, pygame.SRCALPHA)
            surface.blit(self._spritesheet, (0, 0), (self._x * self._sprite_size[0], self._y * self._sprite_size[1], self._sprite_size[0], self._sprite_size[1]))
            add_sprite(self, names, Sprite(Frame(surface, offset=offset)))
            increment(self)
        else:
            if type(duration) == list:
                if len(duration) == 1:
                    sprite_frames = []
                    for i in range(frames):
                        surface = pygame.Surface(self._sprite_size, pygame.SRCALPHA)
                        surface.blit(self._spritesheet, (0, 0), (self._x * self._sprite_size[0], self._y * self._sprite_size[1], self._sprite_size[0], self._sprite_size[1]))
                        sprite_frames.append(Frame(surface, duration[0], offset))
                        increment(self)
                    add_sprite(self, names, Sprite(sprite_frames))
                else:
                    sprite_frames = []
                    for i in range(frames):
                        surface = pygame.Surface(self._sprite_size, pygame.SRCALPHA)
                        surface.blit(self._spritesheet, (0, 0), (self._x * self._sprite_size[0], self._y * self._sprite_size[1], self._sprite_size[0], self._sprite_size[1]))
                        sprite_frames.append(Frame(surface, duration[i], offset))
                        increment(self)
                    add_sprite(self, names, Sprite(sprite_frames))
            else:
                sprite_frames = []
                for i in range(frames):
                    surface = pygame.Surface(self._sprite_size, pygame.SRCALPHA)
                    surface.blit(self._spritesheet, (0, 0), (self._x * self._sprite_size[0], self._y * self._sprite_size[1], self._sprite_size[0], self._sprite_size[1]))
                    sprite_frames.append(Frame(surface, duration, offset))
                    increment(self)
                add_sprite(self, names, Sprite(sprite_frames))

    def load_all_sprites_sequentially(self, start:int = 0, stop:int|None = None):
        for i in range(start, stop if stop != None else (self._width * self._height)):
            surface = pygame.Surface(self._sprite_size, pygame.SRCALPHA)
            surface.blit(self._spritesheet, (0, 0), (self._x * self._sprite_size[0], self._y * self._sprite_size[1], self._sprite_size[0], self._sprite_size[1]))
            self.sprites[i] = Sprite(Frame(surface))
            self._x += 1
            if self._x >= self._width:
                self._x = 0
                self._y += 1

    def __getitem__(self, name:str|int) -> Sprite:
        return self.sprites.get(name)
    
    def __setitem__(self, name:str|int, sprite:Sprite):
        self.sprites[name] = sprite

    def get_sprite(self, name:str|int) -> Sprite:
        return self.sprites.get(name)
    
    def get_frame_of_sprite(self, name:str|int, time:milliseconds) -> Frame:
        return self.sprites[name].get_frame(time)
    
    def check_for_sprite(self, name:str):
        return name in self.sprites
    
    def reverse(self, steps:int):
        for i in range(steps):
            self._x -= 1
            if self._x < 0:
                self._y -= 1
                self._x = self._width - 1
    
    def __str__(self):
        return f"sprites: {self.sprites}, target spritesheet: {self._spritesheet}, sprite size: {self._sprite_size}, position: ({self._x}, {self._y})"
    
    def __repr__(self):
        return f"sprites: {self.sprites}, target spritesheet: {self._spritesheet}, sprite size: {self._sprite_size}, position: ({self._x}, {self._y})"

    def clear(self):
        self.sprites.clear()
        
def load_sprite(file:str, offset:vector2):
    return Sprite(Frame(pygame.image.load(file), offset))
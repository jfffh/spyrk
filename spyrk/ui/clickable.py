import pygame
from typing import Callable
from ..core import globals, rendering

#a clickable UI object. all calls take no arguments.
class Clickable:
    def __init__(self, rect:pygame.FRect, globals:globals.Globals, hovered_on_call:Callable|None = None, post_click_call:Callable|None = None):
        self.rect = rect
        self.globals = globals

        self.hovered_on_call = hovered_on_call
        self.post_click_call = post_click_call

        self.hovered_over = False
        self.clicked = False

    @property
    def position(self):
        return self.rect.center

    def update(self):
        self.hovered_over = False
        self.clicked = False

        if self.rect.collidepoint(self.globals.cursor.position):
            if self.hovered_over == False:
                if self.hovered_on_call != None:
                    self.hovered_on_call()
            self.hovered_over = True

        if self.hovered_over:
            if self.globals.cursor.left_click:
                self.clicked = True
                if self.post_click_call != None:
                    self.post_click_call()

    def draw(self, target:pygame.Surface|rendering.BlitBuffer):
        pass
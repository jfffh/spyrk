import pygame
from .inputs import Keymap, Cursor
from .custom_types import *

#global scope variables
class Globals:
    def __init__(self, screen:pygame.Surface):
        self.screen = screen

        self.delta_time:seconds = 0

        self.keymap = Keymap()
        self.cursor = Cursor()

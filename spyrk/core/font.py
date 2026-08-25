import pygame
from enum import Enum, auto
from .custom_types import *

class X_ALIGNMENT(Enum):
    RIGHT = auto()
    CENTER = auto()
    LEFT = auto()

class Y_ALIGNMENT(Enum):
    TOP = auto()
    CENTER = auto()
    BOTTOM = auto()

#wrapper for the Font class, allows for dynamic sizes, better formatting, etc
class Font:
    def __init__(self, file:str|None):
        self.font_sizes = {}
        self.font_file = file

        self.bold = False
        self.italics = False
        self.underline = False

    def format(self, bold:bool = False, italics:bool = False, underline:bool = False):
        self.bold = bold
        self.italics = italics
        self.underline = underline

    def _get_font(self, font_size:int) -> pygame.Font:
        if not font_size in self.font_sizes:
            self.font_sizes[font_size] = pygame.Font(self.font_file, font_size)
        font:pygame.Font = self.font_sizes[font_size]
        font.set_bold(self.bold)
        font.set_italic(self.italics)
        font.set_underline(self.underline)
        return font

    def _split_into_words(self, text:str) -> list[str]:
        words = text.split(" ")
        splits = []
        for i, word in enumerate(words):
            if "\n" in word:
                splits.append(word)
        
        for split in splits:
            i = words.index(split)
            word = words[i]
            splitted_words = word.split("\n")
            words.pop(i)
            if len(splitted_words) > 1:
                words.insert(i, splitted_words[1])
            words.insert(i, "\n")
            words.insert(i, splitted_words[0])
        
        return words

    def draw_new_text_surface(self, font_size:int, text:str, x_alignment:X_ALIGNMENT, color:color, anti_alias:bool = True, line_wrap:int|None = None):
        font = self._get_font(font_size)
        words = self._split_into_words(text)
        line_size = font.get_linesize()

        surfaces = []
        while len(words) > 0:
            surface, words = self._render_line(words, font, anti_alias, color, line_wrap)
            surfaces.append(surface)
        
        width = max(surfaces, key=lambda x:x.width).width
        rendering_surface = pygame.Surface((width, line_size * len(surfaces)), pygame.SRCALPHA)

        y = 0
        for surface in surfaces:
            if x_alignment == X_ALIGNMENT.CENTER:
                rendering_surface.blit(surface, surface.get_rect(centerx=rendering_surface.width / 2, top=y))
            elif x_alignment == X_ALIGNMENT.LEFT:
                rendering_surface.blit(surface, surface.get_rect(left=0, top=y))
            elif x_alignment == X_ALIGNMENT.RIGHT:
                rendering_surface.blit(surface, surface.get_rect(right=rendering_surface.width, top=y))
            y += line_size
        return rendering_surface

    def draw_text(self, target_surface:pygame.Surface, font_size:int, text:str, position:vector2, x_alignment:X_ALIGNMENT, y_alignment:Y_ALIGNMENT, color:color, anti_alias:bool = True, line_wrap:int|None = None):
        font = self._get_font(font_size)
        words = self._split_into_words(text)
        line_size = font.get_linesize()

        surfaces = []
        while len(words) > 0:
            surface, words = self._render_line(words, font, anti_alias, color, line_wrap)
            surfaces.append(surface)

        height = sum([surface.height for surface in surfaces])

        if y_alignment == Y_ALIGNMENT.CENTER:
            y = position[1] - (height / 2)
        elif y_alignment == Y_ALIGNMENT.TOP:
            y = position[1]
        elif y_alignment == Y_ALIGNMENT.BOTTOM:
            y = position[1] + (height / 2) - line_size
            surfaces.reverse()
        
        for surface in surfaces:
            if x_alignment == X_ALIGNMENT.CENTER:
                target_surface.blit(surface, surface.get_rect(centerx=position[0], top=y))
            elif x_alignment == X_ALIGNMENT.LEFT:
                target_surface.blit(surface, surface.get_rect(left=position[0], top=y))
            elif x_alignment == X_ALIGNMENT.RIGHT:
                target_surface.blit(surface, surface.get_rect(right=position[0], top=y))
            if y_alignment == Y_ALIGNMENT.BOTTOM:
                y -= line_size
            else:
                y += line_size
        
    def _render_line(self, words:list[str], font:pygame.Font, anti_alias:bool, color:color, stop_x:int) -> tuple[pygame.Surface, list[str]]:
        words = words.copy()

        surfaces = []

        x = 0
        i = 0

        for j, word in enumerate(words):
            if word == "\n":
                i += 1
                break

            if j != len(words) - 1:
                surface = font.render(word + " ", anti_alias, color)
            else:
                surface = font.render(word, anti_alias, color)
            x += surface.width
            if stop_x != None and j > 0:
                if x >= stop_x:
                    x -= surface.width
                    break

            surfaces.append(surface)
            i += 1

        for _ in range(i):
            words.pop(0)
            
        rendering_surface = pygame.Surface((x, font.get_linesize()), pygame.SRCALPHA)
        x = 0
        for surface in surfaces:
            rendering_surface.blit(surface, (x, 0))
            x += surface.width

        return rendering_surface, words

    def draw_text_characters(self, font_size:int, text:str, color:color, anti_alias:bool = True):
        font = self._get_font(font_size)
        metrics = font.metrics(text)

        text_surface = font.render(text, anti_alias, color)

        character_surfaces = []
        x = 0
        for i in range(len(text)):
            width = max((metrics[i][1] - metrics[i][0], metrics[i][4]))
            character_surface = pygame.Surface((width, text_surface.height), pygame.SRCALPHA)
            character_surface.blit(text_surface, (-x, 0))
            character_surfaces.append(character_surface)
            x += width
        return character_surfaces

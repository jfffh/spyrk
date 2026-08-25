import pygame
import math
from ..core import rendering, sprite, graphics
from ..core.custom_types import *
from ..core.class_utils import delete_attribute

#basic tilemap class
class Tilemap:
    __slots__ = ("tiles")
    def __init__(self):
        self.tiles = {}

    def set_tile(self, x:int, y:int, tile:str, layer:str = ""):
        if layer in self.tiles:
            self.tiles[layer][(x, y)] = tile
        else:
            self.tiles[layer] = {(x, y):tile}

    def delete_tile(self, x:int, y:int, layer:str = ""):
        del self.tiles[layer][(x, y)]

    def get_tile(self, x:int, y:int, layer:str = ""):
        if layer in self.tiles:
            if (x, y) in self.tiles[layer]:
                return self.tiles[layer][(x, y)]
            else:
                return None
        else:
            return None
    
    def get_layer(self, layer:str):
        return self.tiles.get(layer)
    
    def draw_layer(self, layer:str, tile_size:vector2, spritesheet:sprite.Spritesheet, target:pygame.Surface|rendering.BlitBuffer, buffer_name:str|None = None, time:milliseconds = 0, camera:vector2 = (0, 0), **kwargs):
        tile_center = (tile_size[0] / 2, tile_size[1] / 2)
        use_render_buffer = use_render_buffer = isinstance(target, rendering.BlitBuffer)

        use_kwargs = len(kwargs) > 0

        for tile_position, tile in self.tiles[layer].items():
            frame:sprite.Frame = spritesheet.get_frame_of_sprite(tile, time)
            position = ((tile_position[0] * tile_size[0]) + tile_center[0] + frame.offset[0] - camera[0], (tile_position[1] * tile_size[1]) + tile_center[1] + frame.offset[1] - camera[1])
            if use_kwargs:
                surface = graphics.transform_surface(frame.surface, **kwargs)
            else:
                surface = frame.surface
            if use_render_buffer:
                target.blit_to_buffer(buffer_name, surface, position)
            else:
                target.blit(surface, surface.get_rect(center=position))

    def add_layer(self, layer:str, layer_data:dict[tuple:str]):
        self.tiles[layer] = layer_data

    def draw_layer_with_culling(self, layer:str, tile_size:vector2, spritesheet:sprite.Spritesheet, target:pygame.Surface|rendering.BlitBuffer, target_size:vector2, camera:vector2 = (0, 0), padding:int = 1, buffer_name:str|None = None, time:milliseconds = 0, **kwargs):
        tile_center = (tile_size[0] / 2, tile_size[1] / 2)
        use_render_buffer = use_render_buffer = isinstance(target, rendering.BlitBuffer)

        start_x = (camera[0] // tile_size[0]) - padding + 1
        start_y = (camera[1] // tile_size[1]) - padding + 1

        width = (target_size[0] // tile_size[0]) + padding * 2
        height = (target_size[1] // tile_size[1]) + padding * 2

        tile_layer = self.tiles[layer]

        use_kwargs = len(kwargs) > 0

        for xi in range(width):
            for yi in range(height):
                tile_position = (start_x + xi, start_y + yi)
                if tile_position in tile_layer:
                    tile = tile_layer[tile_position]
                    frame:sprite.Frame = spritesheet.get_frame_of_sprite(tile, time)
                    position = ((tile_position[0] * tile_size[0]) + tile_center[0] + frame.offset[0] - camera[0], (tile_position[1] * tile_size[1]) + tile_center[1] + frame.offset[1] - camera[1])
                    if use_kwargs:
                        surface = graphics.transform_surface(frame.surface, **kwargs)
                    else:
                        surface = frame.surface
                    if use_render_buffer:
                        target.blit_to_buffer(buffer_name, surface, position)
                    else:
                        target.blit(surface, surface.get_rect(center=position))

    def __str__(self):
        return f"layers: {self.tiles.keys()}, all_tiles: {self.tiles}"
    
    def __repr__(self):
        return f"layers: {self.tiles.keys()}, all_tiles: {self.tiles}"
    
    def flood_fill_area_with_tile(self, start_tile_position:vector2, tile_to_fill_with:str|int, layer:str = ""):
        for tile_position in flood_fill_area(self, start_tile_position, layer):
            self.set_tile(tile_position[0], tile_position[1], tile_to_fill_with, layer)

    def clear(self):
        self.tiles.clear()

    def check_for_layer(self, layer:str):
        return layer in self.tiles

    def get_tiles_in_mask(self, mask:list[vector2], center:vector2, layer:str = ""):
        tiles = []
        for tile_position in mask:
            tile_position = (tile_position[0] + center[0], tile_position[1] + center[1])
            tiles.append(self.get_tile(tile_position[0], tile_position[1], layer))
        return tiles

#for flood filling areas in tilemaps
def flood_fill_area(tilemap:Tilemap, start_tile_position:vector2, layer:str = ""):
    start_tile = tilemap.get_tile(start_tile_position[0], start_tile_position[1], layer)
    filled_tiles = set()
    open_tiles = [start_tile_position]
    
    while len(open_tiles) > 0:
        for offset in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            tile_position = (open_tiles[0][0] + offset[0], open_tiles[0][1] + offset[1])
            if tilemap.get_tile(tile_position[0], tile_position[1], layer) == start_tile:
                if not tile_position in filled_tiles:
                    filled_tiles.add(tile_position)
                    open_tiles.append(tile_position)
        open_tiles.pop(0)

    return list(filled_tiles)

#for pre drawing a layer of a tilemap for optimization purposes, assumes there are no animated tiles in the tilemap
class PreDrawnTilemapLayer:
    __slots__ = ("chunk_size", "chunk_half_size", "chunk_tile_size", "chunks")
    def __init__(self):
        pass
    
    def pre_draw(self, size:vector2, chunk_size:vector2, tile_size:vector2, tilemap:Tilemap, spritesheet:sprite.Spritesheet, tilemap_layer:str = "", **kwargs):
        rendering_surface = pygame.Surface(size, pygame.SRCALPHA)
        width_in_tiles = size[0] // tile_size[0]
        height_in_tiles = size[1] // tile_size[1]

        tile_half_size = (tile_size[0] / 2, tile_size[1] / 2)

        for x in range(width_in_tiles):
            for y in range(height_in_tiles):
                tile = tilemap.get_tile(x, y, tilemap_layer)
                if tile != None:
                    position = (x * tile_size[0] + tile_half_size[0], y * tile_size[1] + tile_half_size[1])
                    frame:sprite.Frame = spritesheet.get_frame_of_sprite(tile, 0)
                    surface = graphics.transform_surface(frame.surface, **kwargs)
                    rendering_surface.blit(surface, surface.get_rect(center = position))
        
        self.chunk_size = chunk_size
        self.chunk_half_size = (chunk_size[0] / 2, chunk_size[1] / 2)
        self.chunk_tile_size = (chunk_size[0] / tile_size[0], chunk_size[1] / tile_size[1])
        self.chunks = {}

        width_in_chunks = math.ceil(size[0] / chunk_size[0])
        height_in_chunks = math.ceil(size[1] / chunk_size[1])

        for x in range(width_in_chunks):
            for y in range(height_in_chunks):
                chunk_surface = pygame.Surface(chunk_size, pygame.SRCALPHA)
                chunk_surface.blit(rendering_surface, (0, 0), (x * chunk_size[0], y * chunk_size[1], chunk_size[0], chunk_size[1]))
                self.chunks[(x, y)] = chunk_surface

    def draw(self, target:pygame.Surface|rendering.BlitBuffer, target_size:vector2, camera:vector2 = (0, 0), padding:int = 1, buffer_name:str|None = None):
        use_render_buffer = use_render_buffer = isinstance(target, rendering.BlitBuffer)

        start_x = (camera[0] // self.chunk_size[0]) - padding + 1
        start_y = (camera[1] // self.chunk_size[1]) - padding + 1

        width = (target_size[0] // self.chunk_size[0]) + padding * 2
        height = (target_size[1] // self.chunk_size[1]) + padding * 2

        blit_data = []

        for xi in range(width):
            for yi in range(height):
                chunk_position = (start_x + xi, start_y + yi)
                if chunk_position in self.chunks:
                    surface:pygame.Surface = self.chunks[chunk_position]
                    position = (chunk_position[0] * self.chunk_size[0] - camera[0], chunk_position[1] * self.chunk_size[1] - camera[1])
                    if use_render_buffer:
                        target.blit_to_buffer(buffer_name, surface, position)
                    else:
                        surface = self.chunks[chunk_position]
                        blit_data.append((surface, position))
        
        target.blits(blit_data)

    def clear(self):
        self.chunks = {}
        delete_attribute(self, "chunk_size")
        delete_attribute(self, "chunk_half_size")
        delete_attribute(self, "chunk_tile_size")

def create_tile_mask(x_radius:int, y_radius:int):
    return [(x, y) for x in range(-x_radius, x_radius + 1) for y in range(-y_radius, y_radius + 1)]
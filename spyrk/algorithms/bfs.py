from collections import deque
from typing import Callable
from ..core.custom_types import *
from ..core.math_utils import manhattan_distance

#notes
#tile selector -> (tile_position:vector2, data) -> true if tile satisfies selectors

ORTHOGONAL_OFFSETS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ALL_OFFSETS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

#for searching for a tile that matches the selector.
def bfs_tile_selector(tile_position:vector2, tile_selector:Callable, max_radius:int, offsets:list = ORTHOGONAL_OFFSETS, **data):
    open_tiles = deque([(tile_position, 0)])
    visited_tiles = set()

    while len(open_tiles) > 0:
        current_tile, distance = open_tiles.popleft()

        if tile_selector(current_tile, **data):
            return current_tile
        
        if distance < max_radius:
            for offset in offsets:
                new_tile_position = (current_tile[0] + offset[0], current_tile[1] + offset[1])
                if new_tile_position not in visited_tiles:
                    visited_tiles.add(new_tile_position)
                    open_tiles.append((new_tile_position, distance + 1))

    return None

#for flood filling an area of tiles that match a tile selector
def bfs_tile_filler(tile_position:vector2, tile_selector:Callable, offsets:list = ORTHOGONAL_OFFSETS, **data):
    open_tiles = deque([(tile_position, 0)])
    visited_tiles = {tile_position}

    while len(open_tiles) > 0:
        current_tile, distance = open_tiles.popleft()

        for offset in offsets:
            new_tile_position = (current_tile[0] + offset[0], current_tile[1] + offset[1])
            if new_tile_position not in visited_tiles and tile_selector(new_tile_position, **data):
                visited_tiles.add(new_tile_position)
                open_tiles.append((new_tile_position, distance + 1))

    return visited_tiles
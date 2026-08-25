import math
import itertools
import heapq
from typing import Any, Callable
from ..core.custom_types import *

#notes:
#tile_filter -> (tile_position:vector2, data) -> bool (False if not a valid tiles)
#cost_modifier -> (tile_position:vector2, new_tile_position:vector2, cost:int, data) -> int (revised cost)

ORTHOGONAL_OFFSETS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ALL_OFFSETS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

#generic purpose A* algorithm
def a_star(starting_tile:vector2, target_tile:vector2, max_pathfinding_steps:int, tile_filter:Callable|None = None, cost_modifier:Callable|None = None, offsets:list = ORTHOGONAL_OFFSETS, trace_path_if_fail:bool = False, **data):
    def trace_path(parent_tiles:dict, target_tile:tuple):
        tile_position = target_tile

        path = []

        while tile_position is not None:
            path.append(tile_position)
            tile_position = parent_tiles[tile_position]
        
        path.reverse()

        return path
    
    count = 0

    open_tiles = [(0, 0, count, starting_tile)]; count += 1
    closed_tiles = {starting_tile:0}
    parent_tiles = {starting_tile:None}

    best_tile = starting_tile
    min_distance_to_target = float("inf")

    i = 0

    while len(open_tiles) > 0:
        cost, distance_to_start, priority, tile_position = heapq.heappop(open_tiles)

        if tile_position == target_tile:
            return trace_path(parent_tiles, target_tile)
        
        if (distance_to_target := abs(tile_position[0] - target_tile[0]) + abs(tile_position[1] - target_tile[1])) < min_distance_to_target:
            best_tile = tile_position
            min_distance_to_target = distance_to_target
        
        for offset in offsets:
            new_tile_position = (tile_position[0] + offset[0], tile_position[1] + offset[1])
            
            distance = distance_to_start + 1

            step_cost = 0

            if cost_modifier != None:
                step_cost = cost_modifier(tile_position, new_tile_position, step_cost, data)
            
            if distance + step_cost < closed_tiles.get(new_tile_position, float("inf")):
                if not tile_filter(new_tile_position, data):
                    continue
                closed_tiles[new_tile_position] = distance + step_cost
                heapq.heappush(open_tiles, (distance + step_cost + abs(target_tile[0] - new_tile_position[0]) + abs(target_tile[1] - new_tile_position[1]), distance + step_cost, count, new_tile_position)); count += 1
                parent_tiles[new_tile_position] = tile_position
        
        i += 1
        
        if i > max_pathfinding_steps:
            break
    
    if trace_path_if_fail:
        return trace_path(parent_tiles, best_tile)
    else:
        return []

#multi turn pathfinding A*, can process a path over multiple frames, returning a path to the tile closest to the target every frame
class MultiFramePathfindingAStar:
    def __init__(_self, max_itterations_per_frame:int):
        _self.max_itterations_per_frame = max_itterations_per_frame
        _self.last_start_tile = None
        _self.last_target_tile = None

        _self.count = 0

        _self._open_tiles = None
        _self._closed_tiles = None
        _self._parent_tiles = None
        _self._best_tile = None
        _self._min_distance_to_target = None

        _self.path_finished = True

    def a_star(_self, starting_tile:vector2, target_tile:vector2, tile_filter:Callable|None = None, cost_modifier:Callable|None = None, offsets:list = ORTHOGONAL_OFFSETS, **data):
        if _self.last_start_tile != starting_tile or _self.last_target_tile != target_tile:
            _self.restart(starting_tile, target_tile)
        
        return _self._a_star(target_tile, _self.max_itterations_per_frame, tile_filter, cost_modifier, offsets, **data)

    def restart(_self, starting_tile:vector2, target_tile:vector2):
        _self.count = 0
        _self._open_tiles = [(0, 0, _self.count, starting_tile)]; _self.count += 1
        _self._closed_tiles = {starting_tile:0}
        _self._parent_tiles = {starting_tile:None}
        _self._best_tile = starting_tile
        _self._min_distance_to_target = float("inf")
        _self.last_start_tile = starting_tile
        _self.last_target_tile = target_tile
        _self.path_finished = False

    def _a_star(_self, target_tile:vector2, max_itterations:int, tile_filter:Callable|None = None, cost_modifier:Callable|None = None, offsets:list = ORTHOGONAL_OFFSETS, **data):
        def trace_path(parent_tiles:dict, target_tile:tuple):
            tile_position = target_tile

            path = []

            while tile_position is not None:
                path.append(tile_position)
                tile_position = parent_tiles[tile_position]
                
            path.reverse()

            return path
        
        i = 0

        while len(_self._open_tiles) > 0:
            cost, distance_to_start, priority, tile_position = heapq.heappop(_self._open_tiles)

            if tile_position == target_tile:
                _self.path_finished = True
                return trace_path(_self._parent_tiles, target_tile)
            
            if (distance_to_target := abs(tile_position[0] - target_tile[0]) + abs(tile_position[1] - target_tile[1])) < _self._min_distance_to_target:
                _self._best_tile = tile_position
                _self._min_distance_to_target = distance_to_target

            for offset in offsets:
                new_tile_position = (tile_position[0] + offset[0], tile_position[1] + offset[1])
                
                distance = distance_to_start + 1

                step_cost = 0

                if cost_modifier != None:
                    step_cost = cost_modifier(tile_position, new_tile_position, step_cost, data)
                
                if distance + step_cost < _self._closed_tiles.get(new_tile_position, float("inf")):
                    if not tile_filter(new_tile_position, data):
                        continue
                    _self._closed_tiles[new_tile_position] = distance + step_cost

                    heapq.heappush(_self._open_tiles, (distance + step_cost + abs(target_tile[0] - new_tile_position[0]) + abs(target_tile[1] - new_tile_position[1]), distance + step_cost, _self.count, new_tile_position)); _self.count += 1
                    _self._parent_tiles[new_tile_position] = tile_position

            i += 1

            if i > max_itterations:
                return trace_path(_self._parent_tiles, _self._best_tile)

        return trace_path(_self._parent_tiles, _self._best_tile)

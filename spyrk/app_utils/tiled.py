import pygame
import math
import copy
from xml.etree import ElementTree
from ..core import rendering, sprite, graphics
from ..core.custom_types import *
from ..systems.tilemap import Tilemap, PreDrawnTilemapLayer
from .pymunk import TileShapeIndex, create_circle_shape, create_polygon_shape, bloat_shape
from ..core.file_handling import read_json

#for loading tiled level files.
def parse_tiled_data(path:str):
    def process_properties(element:ElementTree.Element):
        properties = {}
        for child in element:
            name = child.attrib["name"]
            value = child.attrib["value"]
            type = child.attrib.get("type")
            if type == "float":
                value = float(value)
            elif type == "int":
                value = int(value)
            elif type == "bool":
                value = False if value == "false" else True
            properties[name] = value
        return properties
        
    def process_tileset(element:ElementTree.Element, output_data:dict):
        path_parts = element.attrib["source"].split("/")
        output_data["tilesets"].append({"start_gid":int(element.attrib["firstgid"]), "name":path_parts[-1].removesuffix(".tsx")})

    def process_tile_layer(element:ElementTree.Element, output_data:dict):
        width = int(element.attrib["width"])
        height = int(element.attrib["height"])
        tiles_list = list(map(int, element[0].text.replace("\n", "").split(",")))
        tiles = {}
        for x in range(width):
            for y in range(height):
                tile = tiles_list[x + y * width]
                if tile != 0:
                    tiles[(x, y)] = tile
        
        output_data[element.attrib["name"]] = {
            "width":width,
            "height":height,
            "opacity":float(element.attrib.get("opacity", 1)),
            "tiles":tiles
        }

    def process_object_group(element:ElementTree.Element, output_data:dict):
        objects = []
        for child in element:
            object_properties = {}
            for data in child:
                if data.tag == "properties":
                    object_properties = process_properties(data)
            objects.append(
                {
                    "x":round(float(child.attrib["x"])),
                    "y":round(float(child.attrib["y"])),
                    "name":child.attrib["name"],
                    "width":round(float(child.attrib.get("width", 0))),
                    "height":round(float(child.attrib.get("height", 0))),
                    "properties":object_properties
                }
            )

        output_data[element.attrib["name"]] = objects

    file = ElementTree.parse(path)
    file_root = file.getroot()

    output_data = {
        "width":int(file_root.attrib["width"]),
        "height":int(file_root.attrib["height"]),
        "tile_width":int(file_root.attrib["tilewidth"]),
        "tile_height":int(file_root.attrib["tileheight"]),
        "background_color":graphics.convert_hex_color_to_rgb(file_root.attrib["backgroundcolor"]) if "backgroundcolor" in file_root.attrib else None,
        "tilesets":[],
    }

    for child in file_root:
        if child.tag == "properties":
            output_data["properties"] = process_properties(child)
        elif child.tag == "tileset":
            process_tileset(child, output_data)
        elif child.tag == "layer":
            process_tile_layer(child, output_data)
        elif child.tag == "objectgroup":
            process_object_group(child, output_data)
    
    return output_data

#for getting the tileset filename (excluding folder names), with options to remove the .tsx extension
def get_tileset_name(source:str, keep_extension:bool = True):
    tileset_name = ""
    i = len(source) - 1
    character = source[i]
    while not character in ("\\", "/"):
        tileset_name = character + tileset_name
        i -= 1
        character = source[i]

    if not keep_extension:
        tileset_name = tileset_name.removesuffix(".tsx")

    return tileset_name

#a basic spritesheet with better support for tiled gids
class TilesetSpritesheet(sprite.Spritesheet):
    def __init__(self):
        super().__init__()
        self.start_gid = 0
    
    def get_sprite(self, gid:int):
        return super().get_sprite(gid - self.start_gid)
    
    def get_frame_of_sprite(self, gid:int, time:milliseconds):
        return super().get_frame_of_sprite(gid - self.start_gid, time)
    
    def get_all_tile_gids(self):
        return (self.start_gid + id for id in self.sprites)
    
    def __getitem__(self, gid:int) -> sprite.Sprite:
        return self.sprites.get(gid - self.start_gid)
    
    def __str__(self):
        return super().__str__() + ", " + f"start_gid: {self.start_gid}"
    
    def __repr__(self):
        return super().__repr__() + ", " + f"start_gid: {self.start_gid}"
    
    def get_local_id(self, gid:int):
        return gid - self.start_gid
    
#for updating the start_gids of tileset spritesheets
def update_tileset_spritesheets_start_gids(tilesets:list[dict], tileset_spritesheets:dict[TilesetSpritesheet]):
    for tileset in tilesets:
        tileset_spritesheets[tileset["name"]].start_gid = tileset["start_gid"]

#for collectively managing a bunch of tileset spritesheets
class TilesetSpritesheetsManager:
    def __init__(self, tileset_spritesheets:dict[str:TilesetSpritesheet]):
        self.tileset_spritesheets = tileset_spritesheets
        self.tile_gids = {}

    def add_tileset_spritesheet(self, tileset_spritesheet_name:str, tileset_spritesheet:TilesetSpritesheet):
        self.tileset_spritesheets[tileset_spritesheet_name] = tileset_spritesheet

    def update_start_gids(self, tilesets:list[dict]):
        for tileset in tilesets:
            if tileset["name"] in self.tileset_spritesheets:
                self.tileset_spritesheets[tileset["name"]].start_gid = tileset["start_gid"]
        self.tile_gids.clear()
        for tileset_spritesheet_name, tileset_spritesheet in self.tileset_spritesheets.items():
            for gid in tileset_spritesheet.get_all_tile_gids():
                self.tile_gids[gid] = tileset_spritesheet_name

    def get_tile_sprite(self, gid:int):
        return self.tileset_spritesheets[self.tile_gids[gid]].get_sprite(gid)
    
    def get_frame_of_tile_sprite(self, gid:int, time:milliseconds):
        return self.tileset_spritesheets[self.tile_gids[gid]].get_frame_of_sprite(gid, time)
    
    def get_local_id(self, gid:int):
        return self.tileset_spritesheets[self.tile_gids[gid]].get_local_id(gid)
    
    def get_global_id(self, tileset_spritesheet_name:str, local_id:int):
        return self.tileset_spritesheets[tileset_spritesheet_name].start_gid + local_id

    def get_tileset_spritesheet_name(self, gid:int):
        return self.tile_gids[gid]

    def __str__(self):
        return f"tileset_spritesheets: {self.tileset_spritesheets}, tile_gids: {self.tile_gids}"
    
    def __repr__(self):
        return f"tileset_spritesheets: {self.tileset_spritesheets}, tile_gids: {self.tile_gids}"

#standard tilemap with modifications for use with tileset_spritesheets
class TiledTilemap(Tilemap):
    def draw_layer(self, layer:str, tile_size:vector2, tileset_spritesheets_manager:TilesetSpritesheetsManager, target:pygame.Surface|rendering.BlitBuffer, buffer_name:str|None = None, time:milliseconds = 0, camera:vector2 = (0, 0), **kwargs):
        tile_center = (tile_size[0] / 2, tile_size[1] / 2)
        use_render_buffer = isinstance(target, rendering.BlitBuffer)
        use_kwargs = len(kwargs) > 0

        for tile_position, tile in self.tiles[layer].items():
            frame:sprite.Frame = tileset_spritesheets_manager.get_frame_of_tile_sprite(tile, time)
            position = ((tile_position[0] * tile_size[0]) + tile_center[0] + frame.offset[0] - camera[0], (tile_position[1] * tile_size[1]) + tile_center[1] + frame.offset[1] - camera[1])
            if use_kwargs:
                surface = graphics.transform_surface(frame.surface, **kwargs)
            else:
                surface = frame.surface
            if use_render_buffer:
                target.blit_to_buffer(buffer_name, surface, position)
            else:
                target.blit(surface, surface.get_rect(center=position))
            
    def draw_layer_with_culling(self, layer:str, tile_size:vector2, tileset_spritesheets_manager:TilesetSpritesheetsManager, target:pygame.Surface|rendering.BlitBuffer, target_size:vector2, camera:vector2 = (0, 0), padding:int = 1, buffer_name:str|None = None, time:milliseconds = 0, **kwargs):
        tile_center = (tile_size[0] / 2, tile_size[1] / 2)
        use_render_buffer = isinstance(target, rendering.BlitBuffer)

        start_x = (camera[0] // tile_size[0]) - padding + 1
        start_y = (camera[1] // tile_size[1]) - padding + 1

        width = (target_size[0] // tile_size[0]) + padding * 2
        height = (target_size[1] // tile_size[1]) + padding * 2

        use_kwargs = len(kwargs) > 0

        tile_layer = self.tiles[layer]

        for xi in range(width):
            for yi in range(height):
                tile_position = (start_x + xi, start_y + yi)
                if tile_position in tile_layer:
                    tile = tile_layer[tile_position]
                    frame:sprite.Frame = tileset_spritesheets_manager.get_frame_of_tile_sprite(tile, time)
                    position = ((tile_position[0] * tile_size[0]) + tile_center[0] + frame.offset[0] - camera[0], (tile_position[1] * tile_size[1]) + tile_center[1] + frame.offset[1] - camera[1])
                    if use_kwargs:
                        surface = graphics.transform_surface(frame.surface, **kwargs)
                    else:
                        surface = frame.surface
                    if use_render_buffer:
                        target.blit_to_buffer(buffer_name, surface, position)
                    else:
                        target.blit(surface, surface.get_rect(center=position))

#standard pre_drawn_tilemap, with modifications for use with tileset_spritesheets
class TiledPreDrawnTilemapLayer(PreDrawnTilemapLayer):
    def pre_draw(self, size:vector2, chunk_size:vector2, tile_size:vector2, tilemap:Tilemap, tileset_spritesheets_manager:TilesetSpritesheetsManager, tilemap_layer:str = "", **kwargs):
        rendering_surface = pygame.Surface(size, pygame.SRCALPHA)
        width_in_tiles = size[0] // tile_size[0]
        height_in_tiles = size[1] // tile_size[1]

        tile_half_size = (tile_size[0] / 2, tile_size[1] / 2)

        for x in range(width_in_tiles):
            for y in range(height_in_tiles):
                tile = tilemap.get_tile(x, y, tilemap_layer)
                if tile != None:
                    position = (x * tile_size[0] + tile_half_size[0], y * tile_size[1] + tile_half_size[1])
                    frame:sprite.Frame = tileset_spritesheets_manager.get_frame_of_tile_sprite(tile, 0)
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

#standard tile_shape_index with modifications for use with tiled gids
class TiledTileShapeIndex(TileShapeIndex):
    def __init__(self):
        super().__init__()
        self.start_gid = 0

    def get_shapes_for_tile(self, gid:int, copy_shapes:bool = False):
        if copy_shapes:
            return copy.deepcopy(self.tile_shapes.get(gid - self.start_gid, []))
        else:
            return self.tile_shapes.get(gid - self.start_gid, [])
    
    def __getitem__(self, gid:int):
        return self.tile_shapes.get(gid - self.start_gid, [])
    
    def get_all_tile_gids(self):
        return (self.start_gid + id for id in self.tile_shapes)
    
    def __str__(self):
        return super().__str__() + ", " + f"start_gid: {self.start_gid}"
    
    def __repr__(self):
        return super().__repr__() + ", " + f"start_gid: {self.start_gid}"

#for handling groups of tile shape indexes
class TileShapeIndexHandler:
    def __init__(self, tile_shape_indexes:dict[str:TileShapeIndex]):
        self.tile_shape_indexes = tile_shape_indexes
        self.tile_gids = {}

    def add_tile_shape_index(self, tile_shape_index_name:str, tile_shape_index:TileShapeIndex):
        self.tile_shape_indexes[tile_shape_index_name] = tile_shape_index
    
    def update_start_gids(self, tilesets:list[dict]):
        for tileset in tilesets:
            if tileset["name"] in self.tile_shape_indexes:
                self.tile_shape_indexes[tileset["name"]].start_gid = tileset["start_gid"]
        self.tile_gids.clear()
        for tileset_spritesheet_name, tileset_spritesheet in self.tile_shape_indexes.items():
            for gid in tileset_spritesheet.get_all_tile_gids():
                self.tile_gids[gid] = tileset_spritesheet_name

    def get_shapes_for_tile(self, gid:int, copy_shapes:bool = False):
        if gid in self.tile_gids:
            return self.tile_shape_indexes[self.tile_gids[gid]].get_shapes_for_tile(gid, copy_shapes)
        else:
            return []

    def __str__(self):
        return f"tile_shape_indexes: {self.tile_shape_indexes}, tile_gids: {self.tile_gids}"
    
    def __repr__(self):
        return f"tile_shape_indexes: {self.tile_shape_indexes}, tile_gids: {self.tile_gids}"

#for loading in tiled_tile_shape_index's from json files
#formatting identical to the original function in the pymunk app utils
def load_tile_shape_indexes_from_jsons(files:dict[str:str], bloat:float = 0):
    tile_shape_indexes = {}
    for tile_shape_index_name, file in files.items():
        tiles = read_json(file)
        new_tile_shape_index = TiledTileShapeIndex()
        for tile in tiles:
            for shape in tile["shapes"]:
                shape["vertices"] = bloat_shape(shape["vertices"], bloat)
                if shape["shape"] == "polygon":
                    del shape["shape"]
                    new_tile_shape_index.add_shape_for_tile(tile["tile"], create_polygon_shape(None, **shape))
                elif shape["shape"] == "circle":
                    del shape["shape"]
                    new_tile_shape_index.add_shape_for_tile(tile["tile"], create_circle_shape(None, **shape))
        tile_shape_indexes[tile_shape_index_name] = new_tile_shape_index
    return tile_shape_indexes
import pygame
import moderngl
import array
from .custom_types import *
from typing import Any

#for batch rendering a series of surfaces
class BlitBuffer:
    __slots__ = ("blit_data")
    def __init__(self):
        self.blit_data = {}

    def blit_to_buffer(self, buffer_name:str|int, surface:pygame.Surface, center:vector2, special_flags:int = 0):
        if buffer_name in self.blit_data:
            self.blit_data[buffer_name].append((surface, (center[0] - (surface.width / 2), center[1] - (surface.height / 2)), None, special_flags))
        else:
            self.blit_data[buffer_name] = [(surface, (center[0] - (surface.width / 2), center[1] - (surface.height / 2)), None, special_flags)]

    def blit_from_buffer(self, buffer_name:str|int, target:pygame.Surface):
        if buffer_name in self.blit_data:
            target.blits(self.blit_data[buffer_name])
            del self.blit_data[buffer_name]

def from_surface_to_texture(gl_context:moderngl.Context, surface:pygame.Surface):
    texture = gl_context.texture(surface.get_size(), 4)
    texture.filter = (moderngl.NEAREST, moderngl.NEAREST)
    texture.write(pygame.image.tobytes(surface, "RGBA", True))
    return texture

def create_texture(gl_context:moderngl.Context, size:vector2, filter:tuple = (moderngl.NEAREST, moderngl.NEAREST)):
    texture = gl_context.texture(size, 4)
    texture.filter = filter
    return texture

def write_to_texture(texture:moderngl.Texture, surface:pygame.Surface):
    texture.swizzle = "BGRA"
    texture.write(surface.get_view("1"))

def create_data_for_quad_buffer(size:vector2, position:vector2, screen_size:vector2, flip:bool = True, additional_vertex_data:list[list] = [[], [], [], []]):
    unit_x = 2 / screen_size[0]
    unit_y = 2 / screen_size[1]

    half_size = (size[0] / 2, size[1] / 2)

    left = position[0] - half_size[0]
    right = position[0] + half_size[0]
    top = position[1] - half_size[1]
    bottom = position[1] + half_size[1]

    left *= unit_x; left -= 1
    right *= unit_x; right -= 1
    top *= unit_y
    bottom *= unit_y
    if flip:
        top = 1 - top
        bottom = 1 - bottom
    else:
        top -= 1
        bottom -= 1

    return array.array("f", [
        left, top, 0, 0, *additional_vertex_data[0],
        right, top, 1, 0, *additional_vertex_data[1],
        left, bottom, 0, 1, *additional_vertex_data[2],
        right, bottom, 1, 1, *additional_vertex_data[3]
    ])

class TextureArray:
    def __init__(self, gl_context:moderngl.Context, size:vector2, array_length:int):
        self.size = size
        self.array_length = array_length
        self.texture_array = gl_context.texture_array((*size, array_length), 4)

    def from_surface_to_texture(self, surface:pygame.Surface, hash:int):
        self.texture_array.write(pygame.image.tobytes(surface, "RGBA", True), (0, 0, hash, *self.size, 1))

    def use(self, location:int):
        self.texture_array.use(location)

class TextureHandler:
    def __init__(self, gl_context:moderngl.Context, reserved_slots:int):
        self.gl_context = gl_context

        self.reserved_slots = reserved_slots
        self.reserved_texture_slots = {}
        self.texture_slots = []

    def write_to_memory(self, texture:moderngl.Texture|TextureArray):
        hash = len(self.texture_slots) + self.reserved_slots
        self.texture_slots.append(texture)
        texture.use(hash) 
        return hash
    
    def write_to_reserved_memory(self, texture:moderngl.Texture|TextureArray):
        hash = 0
        while hash < len(self.reserved_texture_slots):
            if hash not in self.reserved_texture_slots:
                break
            hash += 1

        self.reserved_texture_slots[hash] = texture
        texture.use(hash)
        return hash

    def clear_memory(self, all:bool = False):
        for texture in self.texture_slots:
            texture.release()
        self.texture_slots.clear()

        if all:
            for texture in self.reserved_texture_slots:
                texture.release()
            self.reserved_texture_slots.clear()

    def release_texture(self, hash:int):
        self.reserved_texture_slots[hash].release()
        del self.reserved_texture_slots[hash]

#buffer input -> (buffer_data, dynamic(bool), interpretation_data)
class Shader:
    def __init__(self, gl_context:moderngl.Context, vertex_shader:str, fragment_shader:str, buffers:dict = {"quad_buffer":(create_data_for_quad_buffer((2, 2), (1, 1), (2, 2)), True, ("2f 2f", "vertex", "texture_coordinates"))}):
        self.gl_context = gl_context
        self.program = self.gl_context.program(vertex_shader, fragment_shader)

        self.buffers:dict[str:moderngl.Buffer] = {}
        for name, data in buffers.items():
            self.buffers[name] = self.gl_context.buffer(data[0], dynamic=data[1])
        
        vertex_array_data = []
        for buffer, data in zip(self.buffers.values(), buffers.values()):
            vertex_array_data.append((buffer, *data[2]))

        self.vertex_array = self.gl_context.vertex_array(self.program, vertex_array_data)

    def update_quad_buffer(self, size:vector2, position:vector2|None, screen_size:vector2, flip:bool = False, additional_vertex_data:list[list] = [[], [], [], []]):
        if position == None:
            _position = (screen_size[0] / 2, screen_size[1] / 2)
        else:
            _position = position
        self.buffers["quad_buffer"].write(create_data_for_quad_buffer(size, _position, screen_size, flip))

    def draw(self, instances:int = -1, **kwargs):
        for key, arg in kwargs.items():
            self.program[key] = arg
        self.vertex_array.render(mode=moderngl.TRIANGLE_STRIP, instances=instances)

    def get_buffer(self, buffer:str) -> moderngl.Buffer:
        return self.buffers[buffer]

    def set_uniforms(self, **kwargs):
        for key, arg in kwargs.items():
            self.program[key] = arg

def create_shader(gl_context:moderngl.Context, vertex_shader_path:str, fragment_shader_path:str, buffers:dict = {"quad_buffer":(create_data_for_quad_buffer((2, 2), (1, 1), (2, 2)), True, ("2f 2f", "vertex", "texture_coordinates"))}):
    with open(vertex_shader_path) as vertex_shader, open(fragment_shader_path) as fragment_shader:
        return Shader(gl_context, vertex_shader.read(), fragment_shader.read(), buffers)

class GLSurface:
    id = 0

    def __init__(self, size:vector2, screen_size:vector2, gl_context:moderngl.Context, texture_handler:TextureHandler, shader:Shader|None = None, position:vector2|None = None):
        self.id = GLSurface.id
        GLSurface.id += 1

        self.texture_handler = texture_handler
        self.gl_context = gl_context

        self.shader = shader

        self.size = size
        self.screen_size = screen_size
        self.position = position

        self.surface = pygame.Surface(size, pygame.SRCALPHA)
        self.texture = create_texture(self.gl_context, self.size)
        self.texture_slot = self.texture_handler.write_to_reserved_memory(self.texture)

    def draw(self, **kwargs):
        self.update_texture()
        self.shader.draw(surface=self.texture_slot, **kwargs)

    def set_uniforms(self, **kwargs):
        self.shader.set_uniforms(kwargs)

    def clear(self):
        self.surface.fill((0, 0, 0, 0))

    def update_texture(self):
        write_to_texture(self.texture, self.surface)

    def kill(self):
        self.texture_handler.release_texture(self.texture_slot)

class RenderBuffer:
    def __init__(self, size:vector2, gl_context:moderngl.Context, texture_handler:TextureHandler, shader:Shader|None = None, texture_filter:tuple = (moderngl.NEAREST, moderngl.NEAREST)):
        self.size = size
        self.gl_context = gl_context
        self.texture_handler = texture_handler

        self.texture = create_texture(self.gl_context, size, texture_filter)
        self.texture_slot = self.texture_handler.write_to_reserved_memory(self.texture)
        self.frame_buffer = self.gl_context.framebuffer(color_attachments=[self.texture])

        self.shader = shader

    def set_as_target(self, clear:bool = True):
        self.frame_buffer.use()
        if clear:
            self.frame_buffer.clear(0, 0, 0, 0)

    def draw(self, target:moderngl.Framebuffer, **kwargs):
        target.use()
        self.shader.draw(surface=self.texture_slot, **kwargs)

    def set_uniforms(self, **kwargs):
        self.shader.set_uniforms(kwargs)

    def clear(self, color:color, alpha:int):
        self.frame_buffer.clear(color[0] / 255, color[1] / 255, color[2] / 255, alpha / 255)

    def kill(self):
        self.texture_handler.release_texture(self.texture_slot)

def initialize_context():
    context = moderngl.create_context()
    context.enable(moderngl.BLEND)
    context.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
    return context

def set_blend_func(context:moderngl.Context, rgb:int, alpha:int):
    context.blend_func = rgb, alpha

def clear_context(context:moderngl.Context):
    context.clear(0, 0, 0, 1)
import os

__all__ = ["inputs", 
           "rendering", 
           "globals", 
           "graphics", 
           "math_utils",
           "fps",
           "class_utils",
           "font",
           "sound",
           "sprite",
           "smart_funcs",
           "file_handling",
           
           "vector2", 
           "milliseconds", 
           "seconds", 
           "color", 
           "degrees", 
           "radians",
           "hex_color",

           "VERTEX_PATH", 
           "FRAGMENT_PATH"
           ]

VERTEX_PATH = "spyrk/core/template_shaders/vertex.vert"
FRAGMENT_PATH = "spryk/core/template_shaders/fragment.frag"

from . import inputs
from . import rendering
from . import globals
from . import graphics
from . import math_utils
from . import fps
from . import class_utils
from . import font
from . import sound
from . import sprite
from . import smart_funcs
from . import file_handling
from .custom_types import *
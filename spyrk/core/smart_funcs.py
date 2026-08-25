import functools
from typing import Callable
from .custom_types import *

#internals
class _Cache:
    def __init__(self):
        self.cached_data = {}

    def get_args_id(self, id_generator:Callable|None, *args, **kwargs):
        if id_generator == None:
            return (str(args), str(kwargs))
        else:
            return id_generator(*args, **kwargs)

    def get_cache_for_function(self, function:Callable, id_generator:Callable|None, *args, **kwargs):
        function_id = function.__qualname__
        args_id = self.get_args_id(id_generator, *args, **kwargs)
        if function_id in self.cached_data:
            function_data = self.cached_data[function_id]
            if args_id in function_data:
                return function_data[args_id]
            else:
                function_data[args_id] = (result := function(*args, **kwargs))
                return result
        else:
            self.cached_data[function_id] = {args_id:(result := function(*args, **kwargs))}
            return result

_CACHE = _Cache()

class _PostFunctionQue:
    def __init__(self):
        self.qued_post_functions = {}

    def que_post_function(self, post_function:Callable, args:list, kwargs:dict, post_function_kwargs:dict):
        self.qued_post_functions[post_function] = (args, kwargs, post_function_kwargs)
    
    def update(self):
        for function, data in self.qued_post_functions.items():
            function(*data[0], **data[1], **data[2])
        self.qued_post_functions.clear()

_POST_FUNCTION_QUE = _PostFunctionQue()

#for updating internal smart func data
def update_smart_funcs():
    _POST_FUNCTION_QUE.update()

#for caching the output of a function (assuming the same inputs always give the same output)
def cache(id_generator:Callable|None = None):
    def decorator(function:Callable):
        @functools.wraps(function)
        def wrapper(*args, **kwargs):
            return _CACHE.get_cache_for_function(function, id_generator, *args, **kwargs)
        return wrapper
    return decorator

#for wrapping functions to set functions to be called before and after another function. post function calls can be collectively qued (update_smart_funcs() must be called eveyr frame to empty the que)
def function_wrapper(pre_function:Callable|None = None, pre_function_kwargs:dict = {}, post_function:Callable|None = None, post_function_kwargs:dict = {}, collective_que_post_function:bool = False):
    def decorator(function:Callable):
        @functools.wraps(function)
        def wrapper(*args, **kwargs):
            if pre_function != None:
                pre_function(*args, **kwargs, **pre_function_kwargs)
            return_data = function(*args, **kwargs)
            if post_function != None:
                if collective_que_post_function:
                    _POST_FUNCTION_QUE.que_post_function(post_function, args[1:], kwargs, post_function_kwargs)
                else:
                    del args[0]
                    post_function(*args[1:], **kwargs, **post_function_kwargs)
            return return_data
        return wrapper
    return decorator
        
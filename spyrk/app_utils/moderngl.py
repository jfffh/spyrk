from typing import Any

class FixedSizeList:
    def __init__(self, size:int, default_value:Any = None):
        self.size = size
        self.default_value = default_value
        self.list = [default_value for i in range(size)]
        self.i = 0
    
    def clear(self):
        for i in range(len(self.list)):
            self.list[i] = self.default_value
    
        self.i = 0

    def append(self, value:Any):
        self.list[self.i] = value
        self.i += 1

    def pop(self):
        self.list[self.i - 1] = None
        self.i -= 1


from ..core.custom_types import *
from ..core.math_utils import interpolate

#for handling the camera and it's movement
class Camera:
    __slot__ = ("x", "y", "target_x", "target_y", "shake_x", "shake_y", "shake_duration")
    def __init__(self):
        self._x, self._y = 0, 0
        self.target_x, self.target_y = self._x, self._y
        self.shake_x, self.shake_y, self.shake_time = 0, 0, 0
        self.initial_shake_x, self.initial_shake_y, self.shake_duration = 0, 0, 0
        self.shake_flip = 1

    @property
    def position(self) -> vector2:
        return self.x, self.y
    
    @property
    def x(self):
        return round(self._x + self.shake_x * self.shake_flip)
    
    @property
    def y(self):
        return round(self._y + self.shake_y * self.shake_flip)
    
    @position.setter
    def position(self, position:vector2):
        self.x, self.y = position

    @x.setter
    def x(self, x:int|float):
        self._x = x

    @y.setter
    def y(self, y:int|float):
        self._y = y

    @property
    def target_position(self) -> vector2:
        return self.target_x, self.target_y
    
    @target_position.setter
    def target_position(self, position:vector2):
        self.target_x, self.target_y = position

    def update(self, delta_time:seconds, interpolation_factor:vector2 = (1, 0.1)):
        self._x = interpolate(self.x, self.target_x, interpolation_factor[0], delta_time)
        self._y = interpolate(self.y, self.target_y, interpolation_factor[1], delta_time)
        if self.shake_duration > 0:
            shake = self.shake_time / self.shake_duration
            if shake > 1:
                self.shake_x, self.shake_y, self.shake_time = 0, 0, 0
                self.initial_shake_x, self.initial_shake_y, self.shake_duration = 0, 0, 0
                return

            self.shake_time += 1000 * delta_time
            self.shake_x = self.initial_shake_x * (1 - shake)
            self.shake_y = self.initial_shake_y * (1 - shake)

            if self.shake_time % 26 < 13:
                self.shake_flip = 1 - 2 * ((self.shake_time % 26) / 13)
            else:
                self.shake_flip = -1 + 2 * (((self.shake_time % 26) - 13) / 13)
            
            self.x += self.shake_flip * self.shake_x
            self.y += self.shake_flip * self.shake_y
    
    def set_target(self, position:vector2):
        self.target_position = position

    def limit(self, min_position:vector2, max_position:vector2):
        self.x = min(max(self.x, min_position[0]), max_position[0])
        self.y = min(max(self.y, min_position[1]), max_position[1])

    def start_shaking(self, shake:vector2, duration:milliseconds):
        if shake[0] > self.shake_x and shake[1] > self.shake_y:
            self.initial_shake_x, self.initial_shake_y = shake
            self.shake_duration = duration


import time

#basic fps counter
class FPSCounter:
    def __init__(self):
        self.last_fps_check = time.perf_counter()
        self.fps = "None"
        self.frames_since_last_check = 0

    def update(self):
        self.frames_since_last_check += 1
        if time.perf_counter() - self.last_fps_check > 1:
            self.fps = self.frames_since_last_check
            self.frames_since_last_check = 0
            self.last_fps_check = time.perf_counter()
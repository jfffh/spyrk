import pygame
from spyrk import *

pygame.init()
screen = pygame.display.set_mode((640, 360), pygame.SRCALPHA)
clock = pygame.time.Clock()

def init():
    global screen

    global scene_manager
    scene_manager = systems.scenes.SceneManager(screen, {}) #scenes need to be registered
    #scene_manager.set_scene()

    global run
    run = True

def main():
    global run, clock

    while run:
        delta_time = clock.tick(60) / 1000

        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                run = False
                scene_manager.current_scene.stop()
                return

        scene_manager.update_scene(delta_time, events)

        if scene_manager.quit:
            run = False
            return

        scene_manager.draw_scene()

        pygame.display.flip()

if __name__ == "__main__":
    init()
    main()
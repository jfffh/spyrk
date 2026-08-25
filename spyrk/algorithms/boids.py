import pygame
import random
import math
from typing import Callable
from dataclasses import dataclass
from ..core.custom_types import *

@dataclass
class Boid:
    position:pygame.Vector2
    velocity:pygame.Vector2
    speed:int
    min_speed:int
    max_speed:int
    min_distance:int
    sensing_distance:int
    steering_forces:dict

    def __post_init__(self):
        self.min_distance = self.min_distance
        self.min_distance_squared = self.min_distance ** 2
        self.sensing_distance_squared = self.sensing_distance ** 2

    def update(self, all_boids:list, delta_time:seconds, **data):
        nearby_boids = []
        nearby_boid_distances = []
        for boid in all_boids:
            if boid is not self:
                distance = self.position.distance_squared_to(boid.position)
                if distance < self.sensing_distance_squared:
                    nearby_boids.append(boid)
                    nearby_boid_distances.append(distance ** 0.5)
            
        arguments = {"boids":nearby_boids, "boid_distances":nearby_boid_distances, **data}
        velocity_delta = pygame.Vector2(0, 0)
        for force, force_bias in self.steering_forces.items():
            delta = force(self, **arguments)
            if delta != None:
                velocity_delta += delta * force_bias

        self.velocity += velocity_delta * self.speed * delta_time
        self.velocity.clamp_magnitude_ip(self.min_speed, self.max_speed)
        self.position += self.velocity * delta_time

    @staticmethod
    def get_alignment_steering(self, boids:list, boid_distances:list, **data):
        steering = pygame.Vector2(0, 0)

        for boid, distance in zip(boids, boid_distances):
            if boid.velocity.length_squared() > 0:
                velocity = boid.velocity.normalize()
                velocity /= distance
                steering += velocity
        
        return steering
        
    @staticmethod
    def get_boid_avoidance_steering(self, boids:list, boid_distances:list, **data):
        steering = pygame.Vector2(0, 0)

        count = 0

        for boid, distance in zip(boids, boid_distances):
            if distance < self.min_distance:
                difference = self.position - boid.position
                if difference.length_squared() > 0:
                    difference.normalize_ip()
                    difference /= distance
                    steering += difference
                    count += 1

        if count > 0:
            return steering
        else:
            return None
        
    @staticmethod
    def get_cohesion_steering(self, boids:list, **data):
        center_of_mass = pygame.Vector2(0, 0)
        for boid in boids:
            center_of_mass += boid.position
        
        if len(boids) > 0:
            center_of_mass /= len(boids)
            difference = (center_of_mass - self.position) - self.velocity
            return difference.normalize()
        else:
            return None

    @staticmethod
    def add_noise(self, **data):
        return pygame.Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
        
    @staticmethod
    def get_target_steering(self, target:pygame.Vector2, **data):
        distance = self.position.distance_to(target)
        if distance < self.min_distance:
            return None
        
        difference = (target - self.position) - self.velocity
        if difference.length_squared() > 0:
            return difference.normalize()
        else:
            None

    @staticmethod
    def get_obstacle_avoidance_steering(self, obstacles:list, **data):
        steering = pygame.Vector2(0, 0)

        count = 0

        for obstacle in obstacles:
            distance = self.position.distance_squared_to(obstacle)
            if distance < self.min_distance_squared:
                difference = self.position - obstacle.position
                if difference.length_squared() > 0:
                    difference.normalize_ip()
                    difference /= distance ** 0.5
                    steering += difference
                    count += 1
        
        if count > 0:
            return steering
        else:
            return None

@dataclass
class BoidFactory:
    speed:int
    min_speed:int
    max_speed:int
    min_distance:int
    sensing_distance:int
    steering_forces:dict
    
    def clone(self, position:pygame.Vector2, velocity:pygame.Vector2):
        return Boid(position, velocity, **self.__dict__)

class BoidGroup:
    def __init__(self, boids:int, spawn_area:pygame.FRect, boid_factory:BoidFactory|object):
        self.boids = [
            boid_factory.clone(
                pygame.Vector2(random.uniform(spawn_area.left, spawn_area.right), random.uniform(spawn_area.top, spawn_area.bottom)),
                pygame.Vector2(random.uniform(-boid_factory.min_speed, boid_factory.min_speed), random.uniform(-boid_factory.min_speed, boid_factory.min_speed)), 
                ) for i in range(boids)
        ]

    def update(self, delta_time:seconds, **data):
        for boid in self.boids:
            boid.update(self.boids, delta_time, **data)

    def set_steering_force_bias(self, steering_force:Callable, bias:float):
        for boid in self.boids:
            boid.steering_forces[steering_force] = bias
    
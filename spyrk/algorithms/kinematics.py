import pygame
import math
from ..core.custom_types import *
from ..core.math_utils import get_shortest_distance_in_radians

def _get_unit_vector(vector:pygame.Vector2):
    return vector / vector.length()

#for inverse kinematic limbs
class KinematicChain:
    class _Segment:
        def __init__(self, start_position:vector2, length:int|float, angle:radians, min_angle_difference:degrees|None = None, max_angle_difference:degrees|None = None):
            self.angle = angle
            self.length = length

            self.position = pygame.Vector2(start_position[0] + math.cos(angle) * length, start_position[1] + math.sin(angle) * length)

            self.min_angle_difference = math.radians(min_angle_difference) if min_angle_difference != None else None
            self.max_angle_difference = math.radians(max_angle_difference) if max_angle_difference != None else None

        @property
        def x(self):
            return self.position[0]
        
        @x.setter
        def x(self, x:int|float):
            self.position.x = x
        
        @property
        def y(self):
            return self.position[1]
        
        @y.setter
        def y(self, y:int|float):
            self.position.y = y

    def __init__(self, base_position:vector2, base_angle:degrees, segments:list[tuple[int|float, degrees]], margin_of_error:float = 0.001, iterations_per_update:int = 20, segment_angle_constraints:list[tuple[degrees, degrees]] = []):
        self._base_position = pygame.Vector2(base_position)
        self.base_angle = math.radians(base_angle)
        self.segments = []

        self.length = 0
        self.margin_of_error = margin_of_error
        self.iterations_per_update = iterations_per_update
        for i, segment in enumerate(segments):
            length, angle = segment
            if i < len(segment_angle_constraints):
                min_angle_difference = segment_angle_constraints[i][0]
                max_angle_difference = segment_angle_constraints[i][1]
            else:
                min_angle_difference = None
                max_angle_difference = None
            if len(self.segments) > 0:
                self.segments.append(self._Segment(self.segments[-1].position, length, math.radians(angle) + self.segments[-1].angle, min_angle_difference, max_angle_difference))
            else:
                self.segments.append(self._Segment(self._base_position, length, math.radians(angle), min_angle_difference, max_angle_difference))
            self.length += length

    def check_if_target_is_reachable(self, target_position:vector2):
        return self._base_position.distance_to(target_position) < self.length

    def check_if_within_margin_of_error(self, target_position:vector2):
        return math.dist(target_position, self.segments[-1].position) < self.margin_of_error

    def iterate(self, target_position:vector2):
        return self._iterate(pygame.Vector2(target_position))

    def _iterate(self, target_position:pygame.Vector2):
        for i in range(len(self.segments) - 1, -1, -1):
            if i == len(self.segments) - 1:
                self.segments[i - 1].position = (_get_unit_vector(self.segments[i - 1].position - target_position) * self.segments[i].length) + target_position
            else:
                self.segments[i - 1].position = (_get_unit_vector(self.segments[i - 1].position - self.segments[i].position) * self.segments[i].length)  + self.segments[i].position

        parent_angle = self.base_angle
        for i in range(len(self.segments)):
            if i == 0:
                self.segments[i].position = (_get_unit_vector(self.segments[i].position - self._base_position) * self.segments[i].length) + self._base_position
                self.segments[i].position, parent_angle = self._apply_angular_constraint(self.segments[i], self.segments[i].position, self._base_position, parent_angle)
            elif i == len(self.segments) - 1:
                self.segments[i].position = (_get_unit_vector(self.segments[i - 1].position - target_position) * self.segments[i].length * -1) + self.segments[i - 1].position
                self.segments[i].position, parent_angle = self._apply_angular_constraint(self.segments[i], self.segments[i].position, self.segments[i - 1].position, parent_angle)
            else:
                self.segments[i].position = (_get_unit_vector(self.segments[i].position - self.segments[i - 1].position) * self.segments[i].length) + self.segments[i - 1].position
                self.segments[i].position, parent_angle = self._apply_angular_constraint(self.segments[i], self.segments[i].position, self.segments[i - 1].position, parent_angle)

    def update(self, target_position:vector2, find_closest_reachable_target:bool = False, ):
        target_position = pygame.Vector2(target_position)

        if self.check_if_target_is_reachable(target_position):
            i = 0
            while i < self.iterations_per_update:
                self._iterate(target_position)
                i += 1
        else:
            if find_closest_reachable_target:
                direction = math.atan2(target_position[1] - self._base_position[1], target_position[0] - self._base_position[0])
                target_position = pygame.Vector2(self._base_position[0] + math.cos(direction) * (self.length - 1), self._base_position[1] + math.sin(direction) * (self.length - 1))
                i = 0
                while i < self.iterations_per_update:
                    self._iterate(target_position)
                    i += 1
            else:
                return
    
    def _apply_angular_constraint(self, segment:_Segment, position:pygame.Vector2, base_position:pygame.Vector2, parent_angle:radians):
        angle = math.atan2(position.y - base_position.y, position.x - base_position.x)
        if segment.min_angle_difference == None or segment.max_angle_difference == None:
            return segment.position, angle

        angle_difference = get_shortest_distance_in_radians(parent_angle, angle)
        if angle_difference > segment.max_angle_difference:
            angle = parent_angle + segment.max_angle_difference
            return base_position + pygame.Vector2(math.cos(angle) * segment.length, math.sin(angle) * segment.length), angle
        elif angle_difference < segment.min_angle_difference:
            angle = parent_angle + segment.min_angle_difference
            return base_position + pygame.Vector2(math.cos(angle) * segment.length, math.sin(angle) * segment.length), angle
        else:
            return segment.position, angle

    @property
    def points(self):
        points = [self._base_position]
        for segment in self.segments:
            points.append(segment.position)
        return points
    
    @property
    def last_point(self):
        return self.segments[-1].position
    
    @property
    def base_position(self):
        return self._base_position
    
    @base_position.setter
    def base_position(self, base_position:vector2):
        difference = base_position - self._base_position
        self._base_position = pygame.Vector2(base_position)
        for segment in self.segments:
            segment.position += difference

#for tails
class TrailingChain:
    def __init__(self, head_position:vector2, segment_lengths:list[int], dampening = 0.6, segment_angle_constraints:list[tuple[degrees, degrees]] = []):
        self.points = [pygame.Vector2(head_position) for i in range(len(segment_lengths) + 1)]
        self.point_velocities = [pygame.Vector2(0, 0) for i in range(len(segment_lengths) + 1)]
        self.segment_lengths = segment_lengths
        self.segment_angles = [0 for i in range(len(segment_lengths) + 1)]
        self.segment_angle_constraints = [(math.radians(constraint[0]), math.radians(constraint[1])) for constraint in segment_angle_constraints]

        self.dampening = dampening

    def update(self, head_position:vector2, head_angle:radians, delta_time:seconds):
        self.points[0].xy = head_position
        self.segment_angles[0] = head_angle

        previous_point = self.points[0]

        i = 1

        constraints_list_length = len(self.segment_angle_constraints)

        for point, velocity, segment_length in zip(self.points[1:], self.point_velocities[1: ], self.segment_lengths):
            old_position = point.xy
            
            point.xy += velocity.xy * delta_time

            difference = point - previous_point
            if difference.length() > segment_length:
                difference.normalize_ip()
                point.xy = previous_point.xy + (difference * segment_length)
            
            self.segment_angles[i] = difference.angle_rad
            if i - 1 < constraints_list_length:
                constraints = self.segment_angle_constraints[i - 1]
                angle_difference = get_shortest_distance_in_radians(self.segment_angles[i - 1], self.segment_angles[i])
                if angle_difference < constraints[0]:
                    point.x = previous_point.x + math.cos(self.segment_angles[i - 1] + constraints[0]) * segment_length
                    point.y = previous_point.y + math.sin(self.segment_angles[i - 1] + constraints[0]) * segment_length
                    self.segment_angles[i] = self.segment_angles[i - 1] + constraints[0]
                if angle_difference > constraints[1]:
                    point.x = previous_point.x + math.cos(self.segment_angles[i - 1] + constraints[1]) * segment_length
                    point.y = previous_point.y + math.sin(self.segment_angles[i - 1] + constraints[1]) * segment_length
                    self.segment_angles[i] = self.segment_angles[i - 1] + constraints[1]
            
            velocity.xy += (point.xy - old_position)

            velocity.xy *= self.dampening ** delta_time

            previous_point = point

            i += 1

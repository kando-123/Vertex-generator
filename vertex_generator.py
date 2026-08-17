from abc import ABC
from typing import override

import math
import random

class VertexGenerator(ABC):
    
    def generate_vertices(self, n: int) -> list[tuple[float, float]]:
        pass

class CentralGenerator(VertexGenerator):
    
    def __init__(self, center: tuple[float, float] = (0, 0), radius: float = 0):
        self.center = center
        self.radius_sdev = radius / 3
    
    def generate_vertex(self) -> tuple[float, float]:
        if self.radius_sdev > 0:
            r = random.gauss(0, self.radius_sdev)
            a = random.gauss(0, math.pi)
            x0, y0 = self.center
            x = x0 + r * math.cos(a)
            y = y0 + r * math.sin(a)
            return (x, y)
        else:
            return self.center
    
    @override
    def generate_vertices(self, n: int) -> list[tuple[float, float]]:
        vertices = list()
        for _ in range(n):
            vertices.append(self.generate_vertex())
        return vertices

class CircularGenerator(VertexGenerator):
    
    def __init__(self, center: tuple[float, float] = (0, 0), radius: float = 1, thickness: float = 0):
        self.center = center
        self.r_mean = radius
        self.r_sdev = thickness / 3
    
    def get_radius(self) -> float:
        return random.gauss(self.r_mean, self.r_sdev) if self.r_sdev > 0 else self.r_mean
    
    @override
    def generate_vertices(self, n: int) -> list[tuple[float, float]]:
        vertices = list()
        alpha = math.tau / n
        beta = random.random() * math.tau
        angle_sdev = alpha / 8
        for i in range(n):
            angle_mean = alpha * i + beta
            angle = random.gauss(angle_mean, angle_sdev)
            radius = self.get_radius()
            x0, y0 = self.center
            x = x0 + radius * math.cos(angle)
            y = y0 + radius * math.sin(angle)
            v = (x, y)
            vertices.append(v)
        return vertices

class OrbitalGenerator(VertexGenerator):
    
    def __init__(self, center: float = 0):
        self.center = CentralGenerator((0, 0), center) if center is not None else None
        self.orbits = list()
        self.weights = list()
    
    def add_orbit(self, radius: float, thickness: float = 0, weight: float = 1):
        self.orbits.append(CircularGenerator((0, 0), radius, thickness))
        self.weights.append(weight)
    
    def allocate_weighted(self, number) -> list[int]: # Funkcja opracowana przez Google Gemini
        
        total_weight = sum(self.weights)
        
        counts_real = [(number * w / total_weight) for w in self.weights]
        counts_integer = [int(val) for val in counts_real]
        counts_remainder = [(counts_real[i] - counts_integer[i], i) for i in range(len(counts_integer))]   # (wartość reszty, pozycja w liście)
        
        number_to_distribute = number - sum(counts_integer)
        
        counts_remainder.sort(key = lambda x: x[0], reverse = True)
        for i in range(number_to_distribute):
            idx = counts_remainder[i][1]
            counts_integer[idx] += 1
            
        return counts_integer
            

    @override
    def generate_vertices(self, n: int = None) -> list[tuple[float, float]]:
        
        vertices = list()
        
        if self.center is not None:
            vertices.append(self.center.generate_vertex())
            n -= 1
        
        counts = self.allocate_weighted(n)
        
        for orbit, count in zip(self.orbits, counts):
            vertices.extend(orbit.generate_vertices(count))
        
        return vertices
    
    def generate_vertices_orbitwise(self, n: int = None) -> list[list[tuple[float, float]]]:
        
        vertices = list()
        
        if self.center is not None:
            vertices.append(self.center.generate_vertex())
            n -= 1
        
        counts = self.allocate_weighted(n)
        
        for orbit, count in zip(self.orbits, counts):
            vertices.append(orbit.generate_vertices(count))
        
        return vertices

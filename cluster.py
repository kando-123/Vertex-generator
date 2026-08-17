from vertex_generator import OrbitalGenerator
from graph import Graph

import random
import math
from itertools import pairwise

class Cluster:
    
    def __init__(self, center, r, n, idx = 0):
        self.center  = center
        self.radius  = r
        self.n_elems = n
        self.start = idx
    
    def __str__(self):
        return f'Cluster{{x:{self.center[0]:.3f},y:{self.center[1]:.3f},r:{self.radius:.3f},n:{self.n_elems},idx:{self.start_index}}}'
    
    def __repr__(self):
        return self.__str__()
    
    def denormalize(self, x_norm: float, y_norm: float) -> tuple[float, float]:
        x0, y0 = self.center
        x = x0 + x_norm * self.radius
        y = y0 + y_norm * self.radius
        return (x, y)
    
    def distance(u: tuple[float, float], v: tuple[float, float]) -> float:
        x1, y1 = u
        x2, y2 = v
        x = abs(x1 - x2)
        y = abs(y1 - y2)
        return random.uniform(math.hypot(x, y), x + y)   # Between Manhattan distance and Euclidean distance
    
    # Returns the dictionary of adjacencies and the dictionary of coordinates, and the past-the-end index
    # The adjacencies are given in form of mapping (start index, end index) : (road category, road distance)
    # The coordinates are given in form of mapping index : (x, y)
    #
    # nog - normalized orbital generator, i.e. whose orbits fall within the unit circle
    def emit(self, nog: OrbitalGenerator) -> tuple[dict[tuple[int, int], tuple[int, float]], dict[int, tuple[float, float]]]:
        
        coords = dict()   # [vertex index] = vertex coords (x, y) scaled to global coords
        angles = dict()   # [vertex index] = angle (polar coordinate)
        orbits = list()   # [orbit index] = list of indices of vertices included
        index  = self.start
        for vertices in nog.generate_vertices_orbitwise(self.n_elems):   # vertices = coords in the orbit, normalized
            orbit = list()   # indices in the orbit
            for (x, y) in vertices:
                orbit.append(index)
                angles[index] = math.atan2(y, x)
                coords[index] = self.denormalize(x, y)   # Save the scaled coordinates
                index += 1
            orbits.append(orbit)
        
        edges = dict()   # [(start, end)] = (road category, road distance)
        if len(orbits[0]) == 1:
            center = orbits[0][0]   # Index of the *single* central vertex
            for neighbor in orbits[1]:   # Indices on the first orbit
                distance = Cluster.distance(coords[center], coords[neighbor])
                edges[(center, neighbor)] = (Graph.ROAD_INSIDE, distance)
                edges[(neighbor, center)] = (Graph.ROAD_INSIDE, distance)
            begin, end = 1, len(orbits) - 1
        else:
            begin, end = 0, len(orbits) - 1
        
        for i in range(begin, end):
            indices = orbits[i] + orbits[i + 1]
            indices.sort(key = angles.get)
            for lhs, rhs in pairwise(indices + [indices[0]]):
                distance = Cluster.distance(coords[lhs], coords[rhs])
                edges[(lhs, rhs)] = (Graph.ROAD_INSIDE, distance)
                edges[(rhs, lhs)] = (Graph.ROAD_INSIDE, distance)
        
        return edges, coords





































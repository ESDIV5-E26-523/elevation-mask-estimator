import numpy as np

def rel_distance(x1, y1, x2, y2) -> float:
    dist = (x1 - x2)**2 + (y1 - y2)**2
    return dist

def distance(x1, y1, x2, y2) -> float:
    dist = np.sqrt(rel_distance(x1, y1, x2, y2))
    return dist

def point_in_segment(line_start: tuple[float, float], line_end: tuple[float, float], point: tuple[float, float]) -> bool:
    lowX = min(line_start[0], line_end[0])
    highX = max(line_start[0], line_end[0])
    lowY = min(line_start[1], line_end[1])
    highY = max(line_start[1], line_end[1])
    return ((point[0] >= lowX and point[0] <= highX) and (point[1] >= lowY and point[1] <= highY))
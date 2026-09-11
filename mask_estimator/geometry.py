import numpy as np

def rel_distance(x1, y1, x2, y2) -> float:
    dist = (x1 - x2)**2 + (y1 - y2)**2
    return dist

def distance(x1, y1, x2, y2) -> float:
    dist = np.sqrt(rel_distance(x1, y1, x2, y2))
    return dist


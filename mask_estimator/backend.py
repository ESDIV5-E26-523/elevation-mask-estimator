from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from mask_estimator.data import Line, Point
from mask_estimator.geometry import *

def calculateLines(points: list[Point]):
    pointcount = len(points)
    if pointcount < 2:
        raise ValueError("must have at least 2 points to draw lines!")
    lines = []
    for i in range(len(points)):
        p1 = points[i]
        p2 = points[i-1]
        line = Line(p1, p2)
        lines.append(line)
    return lines

def line(p1: Point, p2: Point):
    A = (p1.y - p2.y)
    B = (p2.x - p1.x)
    C = (p1.x*p2.y - p2.x*p1.y)
    return A, B, -C

def intersection(L1, L2):
    D  = L1[0] * L2[1] - L1[1] * L2[0]
    Dx = L1[2] * L2[1] - L1[1] * L2[2]
    Dy = L1[0] * L2[2] - L1[2] * L2[0]
    if D != 0:
        x = Dx / D
        y = Dy / D
        return x,y
    else:
        return None


def createRays(lines: list[Line], center: Point, n: int, scale: float) -> tuple[list[Line], list[Point], list[float], list[float]]:
    rays: list[Line] = []
    intersects: list[Point] = []
    heights: list[float] = []
    rads: list[float] = []
    # calculate n rays
    for i in range(n):
        rad = ((2*np.pi)/n)*i

        dx = np.cos(rad)
        dy = np.sin(rad)
        
        x = center.x + dx
        y = center.y + dy

        p = Point(x,y)

        # Iterate over all line segments to find the closest intersection
        min_dist = float("inf")
        sel_inter = None
        inter_line = None
        for l in lines:
            intersect = intersection(line(center, p), line(l.start, l.end))
            if intersect is None:
                continue
            
            inter = Point(intersect[0], intersect[1])

            # Check if the current ray actually passes through the line segment and not just the "infinite" line
            lowX = min(l.start.x, l.end.x)
            highX = max(l.start.x, l.end.x)
            lowY = min(l.start.y, l.end.y)
            highY = max(l.start.y, l.end.y)
            if not ((inter.x >= lowX and inter.x <= highX) and (inter.y >= lowY and inter.y <= highY)):
                continue

            # Find direction vector of the intersection, and check if it points the same way as the ray
            vx = inter.x - center.x
            vy = inter.y - center.y

            dot = (dx*vx) + (dy*vy)
            if dot < 0:
                continue

            # Check if this is the closest valid intersection so far
            dist = rel_distance(center.x, center.y, inter.x, inter.y)
            if dist < min_dist:
                min_dist = dist
                sel_inter = inter
                inter_line = l

        if sel_inter is None or inter_line is None:
            continue
        
        intersects.append(sel_inter)
        ray = Line(start=center, end=sel_inter, scale=scale)
        # ray.true_len = ray.length * scale
        rays.append(ray)
        heights.append(inter_line.height)
        rads.append(rad)

    return rays, intersects, heights, rads

def save_msk_csv(outfile: Path, elevation: list[float], azimuth: list[float]):
    with open(outfile, "w") as f:
        f.write(f";index,azimuth(φ),elevation(θ)\n")
        f.write(f";elevation mask, all values are in radians\n")
        for i in range(len(azimuth)):
            f.write(f"{i:04},{azimuth[i]:.5f},{elevation[i]:.5f}\n")

# todo: make this plot better / more pretty
def plot_msk(outfile: Path, elevation: list[float], azimuth: list[float]):
    fig, ax = plt.subplots(1,1, figsize=(5,8), subplot_kw={"projection": "polar"}, layout="constrained")
    ax.plot(azimuth, elevation)
    ax.set_rmax(np.pi*0.5)
    ax.grid(True)
    plt.savefig(outfile)

def elevationMask(rays: list[Line], heights: list[float], azimuth: list[float], antenna_height: float):
    if not (len(rays) == len(heights) == len(azimuth)):
        raise ValueError("lists must be the same lenght")

    elevation: list[float] = []
    for i in range(len(rays)):
        o = heights[i] - antenna_height
        a = rays[i].true_length
        ele = np.pi*0.5 - np.arctan(o/a)
        elevation.append(ele)

    save_msk_csv(Path("./mask.csv"), elevation, azimuth)
    plot_msk(Path("./polar.svg"), elevation, azimuth)
    

    

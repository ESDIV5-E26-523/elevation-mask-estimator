import numpy as np
from mask_estimator.data import Line, Point, Polygon, Model, Result
from mask_estimator.geometry import point_in_segment

def calculateLines(points: list[Point]) -> list[Line]:
    pointcount = len(points)
    if pointcount < 2:
        raise ValueError("must have at least 2 points to draw lines!")
    lines: list[Line] = []
    for i in range(len(points)):
        p1 = points[i]
        p2 = points[i-1]
        lines.append(Line(p1, p2))
    return lines

def create_polygon(points: list[Point]) -> Polygon:
    if len(points) < 3:
        raise ValueError("must have at least 3 points to draw a polygon")
    lines = [Line(points[i], points[i-1]) for i in range(len(points))]
    return Polygon(points= points, lines= lines)

# todo: include in line dataclass?
def line(p1: Point, p2: Point):
    A = (p1.y - p2.y)
    B = (p2.x - p1.x)
    C = (p1.x*p2.y - p2.x*p1.y)
    return A, B, -C

# todo: rewrite to take line types directly
def intersection(L1, L2) -> Point | None:
    D  = L1[0] * L2[1] - L1[1] * L2[0]
    Dx = L1[2] * L2[1] - L1[1] * L2[2]
    Dy = L1[0] * L2[2] - L1[2] * L2[0]
    if D != 0:
        x = Dx / D
        y = Dy / D
        return Point(x, y)
    else:
        return None

# calculate the line from the source to the closest (if any) intersection with a polygon
# polygon: list of lines creating a closed polygon
# source: point the ray starts in
# direction: Ray angle in radians
def create_ray(polygons: list[Polygon], source: Point, direction: float) -> tuple[Line | None, Line | None, Polygon | None]:
    dx = np.cos(direction)
    dy = np.sin(direction)

    d_ray = Point(source.x + dx, source.y + dy)

    short_ray = None
    hit_segment = None
    hit_poly = None
    # iterate though all lines in the polygon to select the closest intersection
    for poly in polygons:
        for pline in poly.lines:
            intersect = intersection(line(source, d_ray), line(pline.start, pline.end))
            if intersect is None:
                continue
            # Check if the calculated ray is shorter than what we have found so far
            ray = Line(source, intersect)
            if short_ray and ray.length >= short_ray.length:
                continue
            # Check if the current ray actually passes through the line segment and not just the "infinite" line
            if not point_in_segment(pline.start.coordinate(), pline.end.coordinate(), intersect.coordinate()):
                continue
            # Find direction vector of the intersection, and check if it points the same way as the ray
            vx = intersect.x - source.x
            vy = intersect.y - source.y
            dot = (dx*vx) + (dy*vy)
            if dot < 0:
                continue
            # The ray is valid, so save it and it's intersection
            short_ray = ray
            hit_segment = pline
            hit_poly = poly
    return short_ray, hit_segment, hit_poly
        

def createRays(polygons: list[Polygon], center: Point, n: int) -> tuple[list[Line], list[float], list[float]]:
    rays: list[Line] = []
    heights: list[float] = []
    rads: list[float] = []
    # calculate n rays
    for i in range(n):
        rad = ((2*np.pi)/n)*i
        ray, segment, polygon = create_ray(polygons, center, rad)

        if ray is None or segment is None or polygon is None:
            continue
        rays.append(ray)
        heights.append(polygon.height)
        rads.append(rad)

    return rays, heights, rads

def elevation_mask(model: Model, n_rays: int) -> Result:
    result = Result()
    # Exit early if the required model parts are not present
    if model.antenna_pos is None or model.antenna_height is None:
        return result
    rays, heights, azimuths = createRays(model.polygons, model.antenna_pos, n_rays)
    result.ray = rays
    result.azimuth = azimuths

    elevations: list[float] = []
    for i in range(len(rays)):
        # Use trig to get the elevation angle (radians)
        height = heights[i] - model.antenna_height
        length = rays[i].length * model.scale
        elevations.append(np.pi*0.5 - np.arctan(height/length))
    result.elevation = elevations
    return result



    

    

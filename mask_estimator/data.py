import dataclasses
from dataclasses import dataclass, field
from mask_estimator.geometry import distance


@dataclass
class Point:
    x: float
    y: float

    def coordinate(self) -> tuple[float,float]:
        return (self.x, self.y)

@dataclass
class Line:
    start: Point
    end: Point
    height: float = 2.0

    @property
    def center(self) -> Point:
        return Point(
            (self.start.x + self.end.x)/2,
            (self.start.y + self.end.y)/2
        )
    
    @property
    def length(self) -> float:
        return distance(self.start.x, self.start.y, self.end.x, self.end.y)

@dataclass
class Polygon:
    points: list[Point] = field(default_factory=list) # might be redundandt but i don't care
    lines: list[Line] = field(default_factory=list)
    height: float = 2.0


@dataclass
class AppState:
    selected: Point | Line | None = None
    select_idx: int | None = None
    lastclick: Point | None = None

    # todo: find better names for these
    debug: bool = False
    edit_mode: bool = False
    antenna_mode: bool = False
    scale_mode: bool = False

@dataclass
class Result:
    ray: list[Line] = field(default_factory=list)
    azimuth: list[float] = field(default_factory=list)
    elevation: list[float] = field(default_factory=list)

@dataclass
class Model:
    corners: list[Point] = field(default_factory=list) # Only used when drawing new polygons
    lines: list[Line] = field(default_factory=list) # Only used when drawing new polygons
    polygons: list[Polygon] = field(default_factory=list)

    antenna_pos: Point | None = None
    antenna_height: float | None = 1.8

    scale_points: list[Point] = field(default_factory=list)
    scale: float = 0.0365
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
    height: float = 0.0
    scale: float = 1.0

    @property
    def center(self) -> Point:
        return Point(
            (self.start.x + self.end.x)/2,
            (self.start.y + self.end.y)/2
        )
    
    @property
    def length(self) -> float:
        return distance(self.start.x, self.start.y, self.end.x, self.end.y)

    @property
    def true_length(self) -> float:
        return self.length * self.scale

@dataclass
class AppState:
    corners: list[Point] = field(default_factory=list)
    lines: list[Line] = field(default_factory=list)

    rays: list[Line] = field(default_factory=list)
    intersections: list[Point] = field(default_factory=list)

    scale_points: list[Point] = field(default_factory=list)
    antenna_pos: Point | None = None
    antenna_height: float | None = 1.8

    scale: float = 0.0365

    selected: Point | Line | None = None
    select_idx: int | None = None

    debug: bool = False
    edit_mode: bool = False
    antenna_mode: bool = False
    scale_mode: bool = False

    lastclick: Point | None = None

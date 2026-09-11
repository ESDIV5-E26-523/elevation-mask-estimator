# Everything related to saving to and loading from disk

from pathlib import Path
from mask_estimator.data import Point, Line, AppState


def save_points(outfile: Path, points: list[Point]):
    with open(outfile, "w") as file:
        for point in points:
            file.write(f"{point.x:.2f}:{point.y:.2f}\n")

def save_lines(outfile: Path, lines: list[Line]):
    with open(outfile, "w") as file:
        for l in lines:
            file.write(f"{l.start.x}:{l.start.y}:{l.end.x}:{l.end.y}:{l.height:.2f}\n")

def save_antenna(outfile: Path, antenna: Point, height: float):
    with open(outfile, "w") as file:
        file.write(f"{antenna.x:.2f}:{antenna.y:.2f}:{height:.2f}\n")

def save_all(outfolder: Path, state: AppState):
    save_points(outfolder / "points.txt", state.corners)
    save_lines(outfolder / "lines.txt", state.lines)
    save_antenna(outfolder / "antenna.txt", state.antenna_pos, state.antenna_height)

def load_points(infile: Path) -> list[Point]:
    points = []
    with open(infile, "r") as file:
        for line in file.readlines():
            point = line.strip().split(":")
            p = Point(float(point[0]), float(point[1]))
            points.append(p)
    return points

def load_lines(infile: Path) -> list[Line]:
    lines = []
    with open(infile, "r") as file:
        for fLine in file.readlines():
            line = fLine.strip().split(":")
            start = Point(float(line[0]), float(line[1]))
            end = Point(float(line[2]), float(line[3]))
            l = Line(start=start, end=end, height=float(line[4]))
            lines.append(l)
    return lines

def load_antenna(infile: Path) -> tuple[Point, float]:
    with open(infile, "r") as file:
        line = file.readlines()[0]
        point = line.strip().split(":")
        antenna = Point(float(point[0]), float(point[1]))
        height = float(point[2])
        return antenna, height

def load_all(infolder: Path) -> AppState:
    state = AppState()
    state.corners = load_points(infolder / "points.txt")
    state.lines = load_lines(infolder / "lines.txt")
    state.antenna_pos, state.antenna_height = load_antenna(infolder / "antenna.txt")

    return state
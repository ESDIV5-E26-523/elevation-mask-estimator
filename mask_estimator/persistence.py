# Everything related to saving to and loading from disk
import dataclasses, json
from pathlib import Path
from mask_estimator.data import  Point, Line, Polygon, Model

def decode_point(data: dict) -> Point:
    return Point(
        x=data["x"],
        y=data["y"]
    )

def decode_line(data: dict) -> Line:
    return Line(
        start=decode_point(data["start"]),
        end=decode_point(data["end"]),
        height=data["height"]
    )

def decode_polygon(data: dict) -> Polygon:
    return Polygon(
        points = [decode_point(point) for point in data["points"]],
        lines = [decode_line(line) for line in data["lines"]],
        height=data["height"]
    )

def decode_model(data: dict) -> Model:
    return Model(
        corners = [corner for corner in data["corners"]],
        lines = [line for line in data["lines"]],
        polygons = [decode_polygon(polygon) for polygon in data["polygons"]],
        antenna_pos = decode_point(data["antenna_pos"]),
        antenna_height = data["antenna_height"],
        scale_points = [decode_point(point) for point in data["scale_points"]],
        scale = data["scale"]
    )

def save_all(outfolder: Path, model: Model):
    serialized = json.dumps(dataclasses.asdict(model), indent=2)
    with open(outfolder / "model.json", "w") as f:
        f.write(serialized)

def load_all(infolder: Path) -> Model:

    with open(infolder / "model.json", "r") as f:
        serialized = f.read()
    deserialized = json.loads(serialized)
    return decode_model(deserialized)
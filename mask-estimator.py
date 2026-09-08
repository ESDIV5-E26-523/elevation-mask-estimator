# Example file showing a basic pygame "game loop"
import pygame, pygame.font, pygame.event, pygame.draw, string
from pygame.locals import *
from pathlib import Path
from dataclasses import dataclass
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


@dataclass
class Point:
    x: float
    y: float

    def coordinate(self) -> tuple[float,float]:
        return (self.x, self.y)

@dataclass
class Line:
    sX: float
    sY: float
    eX: float
    eY: float
    height: float = 0.0
    true_len: float = 0.0

    def start(self) -> Point:
        return Point(self.sX, self.sY)
    
    def end(self) -> Point:
        return Point(self.eX, self.eY)
    
    def center(self) -> Point:
        return Point((self.sX + self.eX)/2, (self.sY + self.eY)/2)


def save_points(outfile: Path, points: list[Point]):
    with open(outfile, "w") as file:
        for point in points:
            file.write(f"{point.x:.2f}:{point.y:.2f}\n")

def save_lines(outfile: Path, lines: list[Line]):
    with open(outfile, "w") as file:
        for l in lines:
            file.write(f"{l.sX}:{l.sY}:{l.eX}:{l.eY}:{l.height:.2f}\n")


def load_points(infile: Path):
    points = []
    with open(infile, "r") as file:
        for line in file.readlines():
            point = line.strip().split(":")
            p = Point(float(point[0]), float(point[1]))
            points.append(p)
    return points

def load_lines(infile: Path):
    lines = []
    with open(infile, "r") as file:
        for fLine in file.readlines():
            line = fLine.strip().split(":")
            l = Line(int(line[0]), int(line[1]), int(line[2]), int(line[3]), float(line[4]))
            lines.append(l)
    return lines

def relDistance(p1: Point, p2: Point) -> float:
    dist = (p1.x - p2.x)**2 + (p1.y - p2.y)**2
    return dist

def distance(p1: Point, p2: Point) -> float:
    dist = np.sqrt(relDistance(p1, p2))
    return dist


def calculateLines(points: list[Point]):
    pointcount = len(points)
    if pointcount < 2:
        raise ValueError("must have at least 2 points to draw lines!")
    lines = []
    for i in range(len(points)):
        p1 = points[i]
        p2 = points[i-1]
        line = Line(int(p1.x), int(p1.y), int(p2.x), int(p2.y))
        lines.append(line)
    return lines

def drawHeight(lines: list[Line], screen: pygame.Surface, font: pygame.font.Font):
    for l in lines:
        text = font.render(f"{l.height}", True, "green")
        # center = ((l.sX+l.eX)/2,(l.sY+l.eY)/2)
        screen.blit(text, l.center().coordinate())

def calcTrueLen(lines: list[Line], scale: float) -> list[Line]:
    for l in lines:
        dist = distance(l.start(), l.end())
        l.true_len = dist*scale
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


def createRays(lines: list[Line], center: Point, n: int) -> tuple[list[Line], list[Point], list[float], list[float]]:
    rays: list[Line] = []
    intersects: list[Point] = []
    heights: list[float] = []
    rads: list[float] = []
    for i in range(n):
        rad = ((2*np.pi)/n)*i

        dx = np.cos(rad)
        dy = np.sin(rad)
        
        x = center.x + dx
        y = center.y + dy


        p = Point(x,y)
        
        min_dist = float("inf")
        sel_inter = None
        inter_line = None
        for l in lines:
            intersect = intersection(line(center, p), line(l.start(), l.end()))
            if intersect is None:
                continue

            inter = Point(intersect[0], intersect[1])
            lowX = min(l.sX, l.eX)
            highX = max(l.sX, l.eX)
            lowY = min(l.sY, l.eY)
            highY = max(l.sY, l.eY)

            if not ((inter.x >= lowX and inter.x <= highX) and (inter.y >= lowY and inter.y <= highY)):
                continue

            vx = inter.x - center.x
            vy = inter.y - center.y

            dot = (dx*vx) + (dy*vy)

            if dot < 0:
                continue

            # Check if pointing the correct direction
            dist = relDistance(center, inter)
            if dist < min_dist:
                min_dist = dist
                sel_inter = inter
                inter_line = l

        if sel_inter is None or inter_line is None:
            continue
        
        intersects.append(sel_inter)
        ray = Line(int(center.x), int(center.y), sel_inter.x, sel_inter.y)
        ray.true_len = distance(ray.start(), ray.end()) * scale
        rays.append(ray)
        heights.append(inter_line.height)
        rads.append(rad)

    return rays, intersects, heights, rads

def elevationMask(rays: list[Line], heights: list[float], azimuth: list[float], antenna_height: float):

    if not (len(rays) == len(heights) == len(azimuth)):
        raise ValueError("lists must be the same lenght")

    elevation: list[float] = []

    for i in range(len(rays)):
        o = heights[i] - antenna_height
        a = rays[i].true_len
        ele = np.pi*0.5 - np.arctan(o/a)
        elevation.append(ele)

    with open("elevation_msk.csv", "w") as f:
        f.write(f";index,azimuth(φ),elevation(θ)\n")
        f.write(f";elevation mask, all values are in radians\n")
        for i in range(len(azimuth)):
            f.write(f"{i:04},{azimuth[i]:.5f},{elevation[i]:.5f}\n")
    
    fig, ax = plt.subplots(1,1, figsize=(5,8), subplot_kw={"projection": "polar"}, layout="constrained")
    ax.plot(azimuth, elevation)
    ax.set_rmax(np.pi*0.5)
    ax.grid(True)
    # plt.show()
    plt.savefig("out.svg")
    

# https://www.pygame.org/pcr/inputbox/
def get_key():
  while 1:
    event = pygame.event.poll()
    if event.type == KEYDOWN:
      return event.key
    else:
      pass

# https://www.pygame.org/pcr/inputbox/
def display_box(screen, message):
  "Print a message in a box in the middle of the screen"
  fontobject = pygame.font.Font(None,18)
  pygame.draw.rect(screen, (0,0,0),
                   ((screen.get_width() / 2) - 150,
                    (screen.get_height() / 2) - 10,
                    300,20), 0)
  pygame.draw.rect(screen, (255,255,255),
                   ((screen.get_width() / 2) - 152,
                    (screen.get_height() / 2) - 12,
                    304,24), 1)
  if len(message) != 0:
    screen.blit(fontobject.render(message, 1, (255,255,255)),
                ((screen.get_width() / 2) - 100, (screen.get_height() / 2) - 10))
  pygame.display.flip()

# https://www.pygame.org/pcr/inputbox/
def ask(screen, question):
  "ask(screen, question) -> answer"
  pygame.font.init()
  current_string = []
  display_box(screen, question + ": " + "".join(current_string))
  while 1:
    inkey = get_key()
    if inkey == K_BACKSPACE:
      current_string = current_string[0:-1]
    elif inkey == K_RETURN:
      break
    elif inkey == K_MINUS:
      current_string.append("_")
    elif inkey <= 127:
      current_string.append(chr(inkey))
    display_box(screen, question + ": " + "".join(current_string))
  return "".join(current_string)


# some constants
N_RAYS = 500
ANTENNNA_HEIGHT = 1.8

corners: list[Point] = []
lines: list[Line] = []
rays: list[Line] = []
intersects: list[Point] = []

scale_pts: list[Point] = []

selected: Point | Line | None = None
select_idx = 0

antenna_pos = None

# Only initial, refine it after launch
scale = 0.0365

lastclick = None

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1920, 1080))
clock = pygame.time.Clock()
running = True
debug = False
edit = False
antenna = False
scaleMode = False

font = pygame.font.Font('freesansbold.ttf', 16)

currentDir = Path(__file__).parent

raw = Image.open("buildings.png")
img = raw.resize((screen.get_height(), screen.get_height()))
building = pygame.image.fromstring(
    img.tobytes(), img.size, img.mode
).convert()
# building = pygame.image.load("buildings.png")

while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            key = event.key
            #print(pygame.key.name(key))
            # reset corners
            if key == pygame.key.key_code("r"):
                corners = []
                lines = []
                rays = []
                scale_pts = []
                intersects = []
                antenna_pos = None
            if key == pygame.key.key_code("d"):
                debug = not debug  
            if key == pygame.key.key_code("e"):
                edit = not edit  
            if key == pygame.key.key_code("a"):
                antenna = not antenna
            if key == pygame.key.key_code("z"):
                scaleMode = not scaleMode
            # save corners to file
            if key == pygame.key.key_code("s"):
                save_points(currentDir / "corners.txt", corners)
                save_lines(currentDir / "lines.txt", lines)
            # load corners from file
            if key == pygame.key.key_code("l"):
                corners = load_points(currentDir / "corners.txt")
                lines = load_lines(currentDir / "lines.txt")
            # calculate elevation mask
            if key == pygame.key.key_code("c"):
                rays, intersects, heights, rads = createRays(lines, antenna_pos, N_RAYS)
                elevationMask(rays, heights, rads, ANTENNNA_HEIGHT)
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            x = pos[0]
            y = pos[1]
            pPos = Point(x,y)
            lastclick = pos
            # print(pos)
            if edit:
                if selected is None:

                    # Select an element
                    min_dist = float("inf")
                    # loop through all corners
                    for i, p in enumerate(corners):
                        dist = relDistance(pPos, p)
                        if dist < min_dist:
                            min_dist = dist
                            selected = p
                            select_idx = i

                    # loop though all line centers
                    for i, l in enumerate(lines):
                        c = l.center()
                        dist = relDistance(pPos, c)
                        if dist < min_dist:
                            min_dist = dist
                            selected = l
                            select_idx = i

                elif type(selected) == Point:
                    #! currently this resets heights
                    #todo fix that
                    corners[select_idx].x, corners[select_idx].y = pos
                    lines = calculateLines(corners)
                    selected = None
                    select_idx = 0

                if type(selected) == Line:
                    newHeight = float(ask(screen, "Enter height (m)"))
                    lines[select_idx].height = newHeight
                    selected = None
                    select_idx = 0
            elif antenna:
                antenna_pos = pPos
                antenna = False
            elif scaleMode:
                scale_pts.append(pPos)
                scale_pts = scale_pts[-2:]
                if len(scale_pts) == 2:
                    dist_true = float(ask(screen, "Enter distance between points (m)")) #in meters
                    dist = distance(scale_pts[0], scale_pts[1])
                    scale = dist_true / dist
                    print(dist_true)
                    print(dist)
                    print(scale)

            else:
                corners.append(pPos)
                if len(corners) > 1:
                    lines = calculateLines(corners)

    # fill the screen with a color to wipe away anything from last frame
    screen.fill("purple")
    screen.blit(building, (0,0))
    for point in corners:
        if point == selected:
            color = "blue"
        else:
            color = "red"
        pygame.draw.circle(surface=screen, color=color, center=point.coordinate(), radius=5)

    for l in lines:
        if l == selected:
            color = "blue"
        else:
            color = "black"
        pygame.draw.line(surface=screen, color=color, start_pos=l.start().coordinate(), end_pos=l.end().coordinate())

    for p in scale_pts:
        pygame.draw.circle(surface=screen, color="red", center=p.coordinate(), radius=5)

    if antenna_pos:
        pygame.draw.circle(surface=screen, color="gray", center=antenna_pos.coordinate(), radius=25)

    for r in rays:
        if debug:
            pygame.draw.line(surface=screen, color="red", start_pos=r.start().coordinate(), end_pos=r.end().coordinate())
            text = font.render(f"{r.true_len}", True, "blue")
            # center = ((l.sX+l.eX)/2,(l.sY+l.eY)/2)
            screen.blit(text, r.center().coordinate())

    for i, p in enumerate(intersects):
        pygame.draw.circle(surface=screen, color="green", center=p.coordinate(), radius=5)
        if debug:
            text = font.render(f"{i}", True, "blue")
            # center = ((l.sX+l.eX)/2,(l.sY+l.eY)/2)
            screen.blit(text, p.coordinate())


    if debug:
        drawHeight(lines, screen, font)
        if lastclick is not None:
            pygame.draw.circle(surface=screen, color="blue", center=lastclick, radius=2)

    pygame.display.flip()

    clock.tick(10)  # limits FPS to 10

pygame.quit()
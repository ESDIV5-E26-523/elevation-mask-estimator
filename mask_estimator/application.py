import pygame
from pathlib import Path

from mask_estimator.data import Point, Line, AppState, Result, Model
from mask_estimator.gui import Gui
from mask_estimator.persistence import load_all, save_all
from mask_estimator.geometry import rel_distance
from mask_estimator.backend import elevation_mask, calculateLines, create_polygon
from mask_estimator.output import save_msk_csv, plot_msk

currentDir = Path(__file__).parent.parent
N_RAYS = 500


class Application:
    running: bool = True

    def __init__(self) -> None:
        self.state = AppState()
        self.result = Result()
        self.model = Model()
        pygame.init()
        self.gui = Gui()

    def run(self):
        while self.running:
            self.handle_events()
            self.gui.draw_screen(self.state, self.model, self.result)
        pygame.quit()

    def handle_quit(self, event):
        self.running = False

    # todo: Can this be made more pretty?
    def handle_key(self, event):
        key = event.key
        if key == pygame.key.key_code("r"):
            self.state = AppState()
            self.model = Model()
            self.result = Result()
        if key == pygame.key.key_code("d"):
            self.state.debug = not self.state.debug  
        if key == pygame.key.key_code("e"):
            self.state.edit_mode = not self.state.edit_mode  
        if key == pygame.key.key_code("a"):
            self.state.antenna_mode = not self.state.antenna_mode
        if key == pygame.key.key_code("z"):
            self.state.scale_mode = not self.state.scale_mode
        if key == pygame.key.key_code("s"):
            file = Path(self.gui.ask("save as file: ")).parts[-1]
            save_all(currentDir / file, self.model)
        if key == pygame.key.key_code("l"):
            file = Path(self.gui.ask("load file: ")).parts[-1]
            if (currentDir / file).exists():
                self.model = load_all(currentDir / file)
        if key == pygame.key.key_code("c"):
            self.result = elevation_mask(self.model, N_RAYS)
            if self.result is not None:
                save_msk_csv(currentDir / "mask.csv", self.result)
                plot_msk(currentDir / "polar.svg", self.result)
        if key == pygame.key.key_code("n"):
            if len(self.model.corners) >= 3:
                self.model.polygons.append(create_polygon(self.model.corners))
                self.model.corners = []
                self.model.lines = []

    # todo: simplify / split up
    def handle_edit(self, pos: Point):
        
        if self.state.selected is None:

            # Select an element
            min_dist = float("inf")
            # loop through all corners
            for i, p in enumerate(self.model.corners):
                dist = rel_distance(pos.x, pos.y, p.x, p.y)
                if dist < min_dist:
                    min_dist = dist
                    self.state.selected = p
                    self.state.select_idx = i

            # loop though all line centers
            for i, l in enumerate(self.model.lines):
                c = l.center
                dist = rel_distance(pos.x, pos.y, c.x, c.y)
                if dist < min_dist:
                    min_dist = dist
                    self.state.selected = l
                    self.state.select_idx = i

        elif type(self.state.selected) == Point:
            #! currently this resets heights
            #todo fix that
            self.model.corners[self.state.select_idx] = pos
            self.model.lines = calculateLines(self.model.corners)
            self.state.selected = None
            self.state.select_idx = 0

        if type(self.state.selected) == Line:
            newHeight = float(self.gui.ask("Enter height (m)"))
            self.model.lines[self.state.select_idx].height = newHeight
            self.state.selected = None
            self.state.select_idx = 0 

    def handle_antenna(self, pos: Point):
        self.model.antenna_pos = pos
        self.model.antenna_height = float(self.gui.ask("Enter antenna height(m)")) #in meters
        self.state.antenna_mode = False

    def handle_scale(self, pos: Point):
        self.model.scale_points.append(pos)
        self.model.scale_points = self.model.scale_points[-2:]
        if len(self.model.scale_points) == 2:
            dist_true = float(self.gui.ask("Enter distance between points (m)")) #in meters
            scaleLine = Line(start=self.model.scale_points[0], end=self.model.scale_points[1])
            self.scale = dist_true / scaleLine.length


    def handle_mouse(self, event):
        x, y = pygame.mouse.get_pos()
        pos = Point(x,y)
        self.state.lastclick = pos
        if self.state.edit_mode:
            self.handle_edit(pos)
        elif self.state.antenna_mode:
            self.handle_antenna(pos)
        elif self.state.scale_mode:
            self.handle_scale(pos)
        else:
            self.model.corners.append(pos)
            if len(self.model.corners) > 1:
                self.model.lines = calculateLines(self.model.corners) # remove eventually

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.handle_quit(event)
            if event.type == pygame.KEYDOWN:
                self.handle_key(event)
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse(event)

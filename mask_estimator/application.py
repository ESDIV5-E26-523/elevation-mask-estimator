import pygame
from pathlib import Path

from mask_estimator.data import Point, Line, AppState
from mask_estimator.gui import Gui
from mask_estimator.persistence import load_all, save_all
from mask_estimator.backend import *

currentDir = Path(__file__).parent.parent
N_RAYS = 500


class Application:
    running: bool = True

    def __init__(self) -> None:
        self.state = AppState()
        pygame.init()
        self.gui = Gui()

    def run(self):
        while self.running:
            self.handle_events()
            self.gui.draw_screen(self.state)
        pygame.quit()

    def handle_quit(self, event):
        self.running = False

    def handle_key(self, event):
        key = event.key
        if key == pygame.key.key_code("r"):
            self.state = AppState()
        if key == pygame.key.key_code("d"):
            self.state.debug = not self.state.debug  
        if key == pygame.key.key_code("e"):
            self.state.edit_mode = not self.state.edit_mode  
        if key == pygame.key.key_code("a"):
            self.state.antenna_mode = not self.state.antenna_mode
        if key == pygame.key.key_code("z"):
            self.state.scale_mode = not self.state.scale_mode
        if key == pygame.key.key_code("s"):
            save_all(currentDir, self.state)
        if key == pygame.key.key_code("l"):
            self.state = load_all(currentDir)
        if key == pygame.key.key_code("c"):
            self.state.rays, self.state.intersections, heights, rads = createRays(self.state.lines, self.state.antenna_pos, N_RAYS, self.state.scale)
            elevationMask(self.state.rays, heights, rads, self.state.antenna_height)

    def handle_edit(self, pos: Point):
        
        if self.state.selected is None:

            # Select an element
            min_dist = float("inf")
            # loop through all corners
            for i, p in enumerate(self.state.corners):
                dist = rel_distance(pos.x, pos.y, p.x, p.y)
                if dist < min_dist:
                    min_dist = dist
                    self.state.selected = p
                    self.state.select_idx = i

            # loop though all line centers
            for i, l in enumerate(self.state.lines):
                c = l.center
                dist = rel_distance(pos.x, pos.y, c.x, c.y)
                if dist < min_dist:
                    min_dist = dist
                    self.state.selected = l
                    self.state.select_idx = i

        elif type(self.state.selected) == Point:
            #! currently this resets heights
            #todo fix that
            self.state.corners[self.state.select_idx] = pos
            self.state.lines = calculateLines(self.state.corners)
            self.state.selected = None
            self.state.select_idx = 0

        if type(self.state.selected) == Line:
            newHeight = 2 #float(ask(screen, "Enter height (m)"))
            self.state.lines[self.state.select_idx].height = newHeight
            self.state.selected = None
            self.state.select_idx = 0 

    def handle_antenna(self, pos: Point):
        self.state.antenna_pos = pos
        self.state.antenna_height = 1.8 # todo ask user
        self.state.antenna_mode = False

    def handle_scale(self, pos: Point):
        self.state.scale_points.append(pos)
        self.state.scale_points = self.state.scale_points[-2:]
        if len(self.state.scale_points) == 2:
            dist_true = 1.9 #float(ask(screen, "Enter distance between points (m)")) #in meters
            scaleLine = Line(start=self.state.scale_points[0], end=self.state.scale_points[1])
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
            self.state.corners.append(pos)
            if len(self.state.corners) > 1:
                self.state.lines = calculateLines(self.state.corners)    

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.handle_quit(event)
            if event.type == pygame.KEYDOWN:
                self.handle_key(event)
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse(event)

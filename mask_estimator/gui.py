import pygame, pygame.font, pygame.event, pygame.draw
from pygame.locals import *
from pathlib import Path
from PIL import Image
from mask_estimator.data import Line, AppState, Model, Result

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

currentDir = Path(__file__).parent.parent

class Gui:

    def __init__(self) -> None:
        self.screen = pygame.display.set_mode((1280, 720))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font('freesansbold.ttf', 16)
        # todo: do something about the following lines
        raw = Image.open(currentDir / "buildings.png")
        img = raw.resize((self.screen.get_height(), self.screen.get_height()))
        self.building = pygame.image.fromstring(
            img.tobytes(), img.size, img.mode
        ).convert()

    # https://www.pygame.org/pcr/inputbox/
    def ask(self, question):
        "ask(screen, question) -> answer"
        pygame.font.init()
        current_string = []
        display_box(self.screen, question + ": " + "".join(current_string))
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
            display_box(self.screen, question + ": " + "".join(current_string))
        return "".join(current_string)
    
    def draw_background(self, state: AppState):
        self.screen.fill("purple")
        self.screen.blit(self.building, (0,0))

    # todo: prime candidate for some cleanup
    def draw_objects(self, state: AppState, model: Model, result: Result):
        for point in model.corners:
            if point == state.selected:
                color = "blue"
            else:
                color = "red"
            pygame.draw.circle(surface=self.screen, color=color, center=point.coordinate(), radius=5)
    
        for line in model.lines:
            pygame.draw.line(surface=self.screen, color="black", start_pos=line.start.coordinate(), end_pos=line.end.coordinate())

        for polygon in model.polygons:
            for point in polygon.points:
                pygame.draw.circle(surface=self.screen, color="red", center=point.coordinate(), radius=5)
            for line in polygon.lines:
                pygame.draw.line(surface=self.screen, color="blue", start_pos=line.start.coordinate(), end_pos=line.end.coordinate())

        for point in model.scale_points:
            pygame.draw.circle(surface=self.screen, color="red", center=point.coordinate(), radius=3)
    
        if model.antenna_pos:
            pygame.draw.circle(surface=self.screen, color="gray", center=model.antenna_pos.coordinate(), radius=25)
    
        for ray in result.ray:
            pygame.draw.circle(surface=self.screen, color="green", center=ray.end.coordinate(), radius=3)

    def draw_debug(self, state: AppState, model: Model, result: Result):
        # Draw all rays
        for ray in result.ray:
            pygame.draw.line(surface=self.screen, color="red", start_pos=ray.start.coordinate(), end_pos=ray.end.coordinate())
        ray = result.ray[0]
        pygame.draw.line(surface=self.screen, color="green", start_pos=ray.start.coordinate(), end_pos=ray.end.coordinate())
        text = self.font.render(f"{(ray.length*model.scale):.2f}", True, "black")
        self.screen.blit(text, ray.center.coordinate())
        ray = result.ray[len(result.ray)//2]
        pygame.draw.line(surface=self.screen, color="green", start_pos=ray.start.coordinate(), end_pos=ray.end.coordinate())
        text = self.font.render(f"{(ray.length*model.scale):.2f}", True, "black")
        self.screen.blit(text, ray.center.coordinate())

        # todo: figure out a way to show polygon heights

        # Show last clicked location
        if state.lastclick is not None:
            pygame.draw.circle(surface=self.screen, color="blue", center=state.lastclick.coordinate(), radius=3)

    #! It must be possible to do this in a smarter way
    def draw_mode(self, state: AppState):
        x = self.screen.get_width() - 400
        y = 0
        rect = pygame.Rect(x, y, 400, self.screen.get_height())
        pygame.draw.rect(surface=self.screen, color="white", rect=rect)
        text = self.font.render(f"Which mode is active?", True, "black")
        self.screen.blit(text, (x, y)); y+=20
        text = self.font.render(f"debug mode (d): {state.debug}", True, "black")
        self.screen.blit(text, (x, y)); y+=20
        text = self.font.render(f"edit mode (e): {state.edit_mode}", True, "black")
        self.screen.blit(text, (x, y)); y+=20
        text = self.font.render(f"antenna mode (a): {state.antenna_mode}", True, "black")
        self.screen.blit(text, (x, y)); y+=20
        text = self.font.render(f"scale mode (z): {state.scale_mode}", True, "black")
        self.screen.blit(text, (x, y))       

    def draw_screen(self, state: AppState, model: Model, result: Result):
        self.draw_background(state)
        self.draw_objects(state, model, result)
        self.draw_mode(state)
        if state.debug:
            self.draw_debug(state, model, result)

        pygame.display.flip()
    
        self.clock.tick(10)  # limits FPS to 10
import pygame, pygame.font, pygame.event, pygame.draw, string
from pygame.locals import *
from pathlib import Path
from PIL import Image
from mask_estimator.data import Point, Line, AppState

# some constants
N_RAYS = 500



def drawHeight(lines: list[Line], screen: pygame.Surface, font: pygame.font.Font):
    for l in lines:
        text = font.render(f"{l.height}", True, "green")
        # center = ((l.sX+l.eX)/2,(l.sY+l.eY)/2)
        screen.blit(text, l.center.coordinate())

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




currentDir = Path(__file__).parent

class Gui:

    def __init__(self) -> None:
        self.screen = pygame.display.set_mode((1920, 1080))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font('freesansbold.ttf', 16)
        raw = Image.open(currentDir.parent / "buildings.png")
        img = raw.resize((self.screen.get_height(), self.screen.get_height()))
        self.building = pygame.image.fromstring(
            img.tobytes(), img.size, img.mode
        ).convert()

    def draw_background(self, state: AppState):
        self.screen.fill("purple")
        self.screen.blit(self.building, (0,0))

    def draw_objects(self, state: AppState):
        for point in state.corners:
            if point == state.selected:
                color = "blue"
            else:
                color = "red"
            pygame.draw.circle(surface=self.screen, color=color, center=point.coordinate(), radius=5)
    
        for line in state.lines:
            if line == state.selected:
                color = "blue"
            else:
                color = "black"
            pygame.draw.line(surface=self.screen, color=color, start_pos=line.start.coordinate(), end_pos=line.end.coordinate())
    
        for point in state.scale_points:
            pygame.draw.circle(surface=self.screen, color="red", center=point.coordinate(), radius=3)
    
        if state.antenna_pos:
            pygame.draw.circle(surface=self.screen, color="gray", center=state.antenna_pos.coordinate(), radius=25)
    
        for point in state.intersections:
            pygame.draw.circle(surface=self.screen, color="green", center=point.coordinate(), radius=3)

    def draw_debug(self, state: AppState):
        # Draw all rays
        for ray in state.rays:
            pygame.draw.line(surface=self.screen, color="red", start_pos=ray.start.coordinate(), end_pos=ray.end.coordinate())

        # Show height of all lines
        drawHeight(state.lines, self.screen, self.font)

        # Show last clicked location
        if state.lastclick is not None:
            pygame.draw.circle(surface=self.screen, color="blue", center=state.lastclick.coordinate(), radius=3)

    def draw_screen(self, state: AppState):
        self.draw_background(state)
        self.draw_objects(state)
        if state.debug:
            self.draw_debug(state)

        pygame.display.flip()
    
        self.clock.tick(10)  # limits FPS to 10
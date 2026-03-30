from pygame import *
from settings import *
from player import Player
init()

class Game:
    def __init__(self):
        init()

        self.window = display.set_mode((WIDTH, HEIGHT))
        display.set_caption("Game")
        self.clock = time.Clock()
        self.running = True


        self.inventory = Rect(WIDTH - 70, 50, 50, 50)

    def gui_inventory(self):
        inv = Rect(WIDTH - 70, 150, 50, 50)


    def run(self):
        while self.running:
            self.events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

    def events(self):
        while self.running:
            for e in event.get():
                if e.type == QUIT:
                    running = False
                    quit()

    def update(self):
        self.input()
        self.rect.x += self.direction.x * self.speed

    def draw(self):
        self.window.fill(COLOR_BG)

        draw.rect(self.window, PLAYER_COLOR, self.player)
        draw.rect(self.window, INVENTORY_COLOR, self.inventory)

        display.flip()

if __name__ == '__main__':
    game = Game()
    game.run()






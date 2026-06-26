import pygame
import sys
from scripts.game import Game
from scripts import sound

def main():
    pygame.init()
    sound.init()

    screen = pygame.display.set_mode((960, 540))
    pygame.display.set_caption("Flame Runner")

    game = Game(screen)
    game.run()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()

import pygame
import menu, options, skins, game


def main():
    pygame.init()

    # Get the current monitor resolution
    monitor_info = pygame.display.Info()
    SCREEN_W = monitor_info.current_w
    SCREEN_H = monitor_info.current_h

    # Initialize in Fullscreen mode
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
    pygame.display.set_caption("Sliding Puzzle Game")

    state = "MENU"

    while state != "QUIT":
        if state == "MENU":
            state = menu.run_menu(screen)
        elif state == "GAME":
            state = game.run_game(screen)
        elif state == "OPTIONS":
            state = options.run_options(screen)
        elif state == "SKINS":
            state = skins.run_skins(screen)

    pygame.quit()


if __name__ == "__main__":
    main()
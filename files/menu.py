import pygame


def run_menu(screen):
    screen_w, screen_h = screen.get_size()
    font = pygame.font.SysFont("Arial", 50, bold=True)

    # Button dimensions
    btn_w, btn_h = 250, 60
    center_x = screen_w // 2 - btn_w // 2

    # Define Buttons
    btn_play = pygame.Rect(center_x, screen_h // 2 - 120, btn_w, btn_h)
    btn_options = pygame.Rect(center_x, screen_h // 2 - 40, btn_w, btn_h)
    btn_skins = pygame.Rect(center_x, screen_h // 2 + 40, btn_w, btn_h)
    btn_quit = pygame.Rect(center_x, screen_h // 2 + 120, btn_w, btn_h)

    while True:
        screen.fill((15, 15, 15))  # Dark Background

        # Draw Buttons
        for btn, text, color in [
            (btn_play, "PLAY", (0, 200, 100)),
            (btn_options, "OPTIONS", (0, 100, 200)),
            (btn_skins, "SKINS", (200, 150, 0)),
            (btn_quit, "QUIT", (200, 50, 50))
        ]:
            pygame.draw.rect(screen, color, btn, border_radius=12)
            txt_surf = font.render(text, True, (255, 255, 255))
            screen.blit(txt_surf, txt_surf.get_rect(center=btn.center))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_play.collidepoint(event.pos): return "GAME"
                if btn_options.collidepoint(event.pos): return "OPTIONS"
                if btn_skins.collidepoint(event.pos): return "SKINS"
                if btn_quit.collidepoint(event.pos): return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: return "QUIT"
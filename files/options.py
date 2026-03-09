import pygame
import save_manager


def run_options(screen):
    screen_w, screen_h = screen.get_size()

    # Load the current save state
    level, coins, skin_idx, unlocked, auto_skip = save_manager.load_game()

    font_title = pygame.font.SysFont("Arial", 50, bold=True)
    font_btn = pygame.font.SysFont("Arial", 35, bold=True)

    # Button Dimensions
    btn_w, btn_h = 350, 70

    # Center coordinates
    center_x = screen_w // 2
    center_y = screen_h // 2

    # Create Rectangles perfectly centered
    toggle_btn = pygame.Rect(center_x - (btn_w // 2), center_y - 40, btn_w, btn_h)
    back_btn = pygame.Rect(center_x - (btn_w // 2), center_y + 60, btn_w, btn_h)

    while True:
        screen.fill((20, 20, 25))  # Dark theme background

        # Draw Title
        title_txt = font_title.render("OPTIONS", True, (255, 255, 255))
        screen.blit(title_txt, title_txt.get_rect(center=(center_x, 100)))

        # --- DRAW TOGGLE BUTTON ---
        # Change color based on whether it is active or not
        btn_color = (0, 200, 100) if auto_skip else (100, 100, 100)
        pygame.draw.rect(screen, btn_color, toggle_btn, border_radius=12)

        toggle_text = f"AUTO-SKIP NEXT: {'ON' if auto_skip else 'OFF'}"
        t_txt = font_btn.render(toggle_text, True, (255, 255, 255))
        screen.blit(t_txt, t_txt.get_rect(center=toggle_btn.center))

        # --- DRAW BACK BUTTON ---
        pygame.draw.rect(screen, (200, 50, 50), back_btn, border_radius=12)
        b_txt = font_btn.render("BACK TO MENU", True, (255, 255, 255))
        screen.blit(b_txt, b_txt.get_rect(center=back_btn.center))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"

            if event.type == pygame.MOUSEBUTTONDOWN:
                if toggle_btn.collidepoint(event.pos):
                    # Flip the boolean value (True becomes False, False becomes True)
                    auto_skip = not auto_skip
                    # Save immediately
                    save_manager.save_game(level, coins, skin_idx, unlocked, auto_skip)

                if back_btn.collidepoint(event.pos):
                    return "MENU"

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "MENU"
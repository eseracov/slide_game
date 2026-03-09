import pygame
import save_manager


def run_skins(screen):
    screen_w, screen_h = screen.get_size()
    level, coins, selected_skin, unlocked , auto_skip= save_manager.load_game()
    try:
        sheet = pygame.image.load("skins_sheet.png").convert_alpha()
    except:
        return "MENU"

    # New 8x5 seamless dimensions
    SKIN_SIZE = 90
    COLS, ROWS = 8, 5
    COST = 10

    # Slice the sheet
    skins_list = []
    for i in range(COLS * ROWS):
        col, row = i % COLS, i // COLS
        surf = pygame.Surface((SKIN_SIZE, SKIN_SIZE), pygame.SRCALPHA)
        surf.blit(sheet, (0, 0), (col * SKIN_SIZE, row * SKIN_SIZE, SKIN_SIZE, SKIN_SIZE))
        skins_list.append(surf)

    DS, GAP = 78, 10
    start_x = (screen_w - (COLS * (DS + GAP))) // 2
    start_y = 160
    font = pygame.font.SysFont("Arial", 28, bold=True)

    while True:
        screen.fill((20, 20, 26))

        # Header
        h_txt = font.render(f"SKIN SHOP | COINS: {coins}", True, (255, 215, 0))
        screen.blit(h_txt, h_txt.get_rect(center=(screen_w // 2, 80)))

        back_rect = pygame.Rect(40, 40, 110, 45)
        pygame.draw.rect(screen, (200, 50, 50), back_rect, border_radius=8)
        screen.blit(font.render("BACK", True, (255, 255, 255)), (55, 47))

        # Draw Grid
        for i in range(len(skins_list)):
            r, c = i // COLS, i % COLS
            rect = pygame.Rect(start_x + c * (DS + GAP), start_y + r * (DS + GAP), DS, DS)

            # Draw Skin
            scaled = pygame.transform.scale(skins_list[i], (DS, DS))
            if i not in unlocked:
                scaled.fill((30, 30, 30), special_flags=pygame.BLEND_RGB_MULT)  # Dim locked
            screen.blit(scaled, rect)

            # Highlight Active
            if i == selected_skin:
                pygame.draw.rect(screen, (255, 255, 255), rect.inflate(8, 8), 3, border_radius=6)

            # Show Lock/Price
            if i not in unlocked:
                price = font.render("10", True, (200, 200, 200))
                screen.blit(price, price.get_rect(center=rect.center))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_rect.collidepoint(event.pos): return "MENU"

                # Check Icon Clicks
                for i in range(len(skins_list)):
                    r, c = i // COLS, i % COLS
                    rect = pygame.Rect(start_x + c * (DS + GAP), start_y + r * (DS + GAP), DS, DS)
                    if rect.collidepoint(event.pos):
                        if i in unlocked:
                            selected_skin = i
                        elif coins >= COST:
                            coins -= COST
                            unlocked.append(i)
                            selected_skin = i
                        # Save the choice immediately
                        save_manager.save_game(level, coins, selected_skin, unlocked)

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "MENU"
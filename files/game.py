import pygame
import random
import math
import maze_logic
import save_manager

# Configuration
GRID_COLS, GRID_ROWS = 7, 7
TILE_SIZE = 90
PLAYER_SIZE = 80
ANIM_SPEED = 0.35


def get_skin_color(surface):
    avg_color = pygame.transform.average_color(surface)
    return (avg_color[0], avg_color[1], avg_color[2])


def run_game(screen):
    screen_w, screen_h = screen.get_size()
    clock = pygame.time.Clock()

    # --- AUDIO SETUP ---
    pygame.mixer.init()
    try:
        pygame.mixer.music.load("bg_music.mp3")
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)

        sfx_move = pygame.mixer.Sound("slide.mp3")
        sfx_hit = pygame.mixer.Sound("hit.mp3")
        sfx_coin = pygame.mixer.Sound("coin.mp3")
        sfx_win = pygame.mixer.Sound("win.mp3")
    except Exception as e:
        print(f"Audio error: {e}")
        sfx_move = sfx_hit = sfx_coin = sfx_win = None

    def play_sound(sfx):
        if sfx: sfx.play()

    # 1. Load Data
    level_num, total_coins, skin_idx, unlocked, auto_skip = save_manager.load_game()
    try:
        sheet = pygame.image.load("skins_sheet.png").convert_alpha()
        full_size_skin = pygame.Surface((90, 90), pygame.SRCALPHA)
        col, row = skin_idx % 8, skin_idx // 8
        full_size_skin.blit(sheet, (0, 0), (col * 90, row * 90, 90, 90))
        base_player_skin = pygame.transform.scale(full_size_skin, (PLAYER_SIZE, PLAYER_SIZE))
        skin_color = get_skin_color(base_player_skin)
    except:
        base_player_skin = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE))
        base_player_skin.fill((255, 255, 255))
        skin_color = (200, 200, 200)

    OFFSET_X = (screen_w - (GRID_COLS * TILE_SIZE)) // 2
    OFFSET_Y = (screen_h - (GRID_ROWS * TILE_SIZE)) // 2

    def init_level():
        g, start = maze_logic.get_valid_level(GRID_COLS, GRID_ROWS)
        pntd = [[False for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        pntd[start[1]][start[0]] = True

        is_treasure = (level_num % 5 == 0)
        num_coins = 10 if is_treasure else 2
        l_color = (255, 215, 0) if is_treasure else skin_color

        empty = [(r, c) for r in range(GRID_ROWS) for c in range(GRID_COLS) if g[r][c] == 0 and (c, r) != start]
        cns = random.sample(empty, min(len(empty), num_coins))

        vx, vy = OFFSET_X + start[0] * TILE_SIZE, OFFSET_Y + start[1] * TILE_SIZE
        return g, pntd, cns, start[0], start[1], vx, vy, l_color

    grid, painted, coins, px, py, vx, vy, p_color = init_level()
    total_to_paint = sum(row.count(0) for row in grid)

    # --- ANIMATION VARIABLES ---
    trail = []
    was_moving = False
    last_dx, last_dy = 0, 0

    current_w, current_h = PLAYER_SIZE, PLAYER_SIZE
    target_w, target_h = PLAYER_SIZE, PLAYER_SIZE
    vel_w, vel_h = 0.0, 0.0

    time_ticks = 0
    state = "PLAYING"

    while True:
        time_ticks += 1
        screen.fill((15, 15, 18))

        # --- MOVEMENT & IMPACT LOGIC ---
        target_vx, target_vy = OFFSET_X + px * TILE_SIZE, OFFSET_Y + py * TILE_SIZE
        dist_x, dist_y = target_vx - vx, target_vy - vy

        vx += dist_x * ANIM_SPEED
        vy += dist_y * ANIM_SPEED

        is_moving = abs(dist_x) > 2 or abs(dist_y) > 2

        if is_moving:
            if last_dx != 0: target_w, target_h = PLAYER_SIZE + 20, PLAYER_SIZE - 15
            if last_dy != 0: target_w, target_h = PLAYER_SIZE - 15, PLAYER_SIZE + 20

            trail.append((vx, vy))
            if len(trail) > 5: trail.pop(0)
            was_moving = True

        elif was_moving:
            was_moving = False
            vx, vy = target_vx, target_vy
            play_sound(sfx_hit)

            if last_dx != 0: target_w, target_h = PLAYER_SIZE - 35, PLAYER_SIZE + 25
            if last_dy != 0: target_w, target_h = PLAYER_SIZE + 25, PLAYER_SIZE - 35
        else:
            target_w, target_h = PLAYER_SIZE, PLAYER_SIZE
            if trail: trail.pop(0)

        # --- SPRING PHYSICS ---
        vel_w += (target_w - current_w) * 0.4
        vel_h += (target_h - current_h) * 0.4
        vel_w *= 0.7
        vel_h *= 0.7
        current_w += vel_w
        current_h += vel_h

        # --- DRAW GRID & PAINT ---
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                rect = (OFFSET_X + c * TILE_SIZE, OFFSET_Y + r * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                if grid[r][c] == 1:
                    pygame.draw.rect(screen, (35, 35, 40), rect, border_radius=8)
                elif painted[r][c]:
                    pygame.draw.rect(screen, p_color, rect)
                    pygame.draw.rect(screen,
                                     (min(p_color[0] + 30, 255), min(p_color[1] + 30, 255), min(p_color[2] + 30, 255)),
                                     rect, 2)
                pygame.draw.rect(screen, (25, 25, 30), rect, 1)

        # --- DRAW COINS ---
        pulse = math.sin(time_ticks * 0.1) * 3
        for cr, cc in coins:
            pos = (OFFSET_X + cc * TILE_SIZE + TILE_SIZE // 2, OFFSET_Y + cr * TILE_SIZE + TILE_SIZE // 2)
            pygame.draw.circle(screen, (255, 215, 0), pos, 20 + pulse)
            pygame.draw.circle(screen, (255, 255, 255), pos, 12 + pulse)

        # --- DRAW PLAYER & TRAIL ---
        dynamic_skin = pygame.transform.scale(base_player_skin, (int(current_w), int(current_h)))
        off_x = (TILE_SIZE - current_w) // 2
        off_y = (TILE_SIZE - current_h) // 2

        for i, pos in enumerate(trail):
            t_surf = dynamic_skin.copy()
            t_surf.set_alpha((i + 1) * 30)
            screen.blit(t_surf, (pos[0] + off_x, pos[1] + off_y))

        screen.blit(dynamic_skin, (vx + off_x, vy + off_y))

        # --- HUD ---
        prog = sum(row.count(True) for row in painted) / total_to_paint
        font = pygame.font.SysFont("Arial", 32, bold=True)
        screen.blit(font.render(f"LVL {level_num}  COINS {total_coins}", True, (255, 255, 255)), (40, 40))

        bar_w = screen_w - 400
        pygame.draw.rect(screen, (30, 30, 35), (200, screen_h - 60, bar_w, 20), border_radius=10)
        pygame.draw.rect(screen, p_color, (200, screen_h - 60, bar_w * prog, 20), border_radius=10)

        # --- WIN SCREEN DRAWING ---
        if state == "WIN_SCREEN":
            overlay = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))
            next_btn = pygame.Rect(screen_w // 2 - 80, screen_h // 2, 160, 50)
            pygame.draw.rect(screen, (0, 200, 100), next_btn, border_radius=12)
            screen.blit(font.render("NEXT", True, (255, 255, 255)), (screen_w // 2 - 38, screen_h // 2 + 8))

        pygame.display.flip()

        # --- INPUT LOGIC ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                return "QUIT"

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.mixer.music.stop()
                    return "MENU"

                if state == "PLAYING" and not is_moving:
                    dx, dy = 0, 0
                    if event.key == pygame.K_UP:
                        dy, last_dx, last_dy = -1, 0, -1
                    elif event.key == pygame.K_DOWN:
                        dy, last_dx, last_dy = 1, 0, 1
                    elif event.key == pygame.K_LEFT:
                        dx, last_dx, last_dy = -1, -1, 0
                    elif event.key == pygame.K_RIGHT:
                        dx, last_dx, last_dy = 1, 1, 0

                    if dx != 0 or dy != 0:
                        play_sound(sfx_move)

                        while 0 <= px + dx < GRID_COLS and 0 <= py + dy < GRID_ROWS and grid[py + dy][px + dx] == 0:
                            px += dx
                            py += dy
                            painted[py][px] = True
                            if (py, px) in coins:
                                coins.remove((py, px))
                                total_coins += 1
                                play_sound(sfx_coin)

                        # --- WIN CONDITION ---
                        if sum(row.count(True) for row in painted) == total_to_paint:
                            play_sound(sfx_win)
                            save_manager.save_game(level_num + 1, total_coins, skin_idx, unlocked, auto_skip)

                            if auto_skip:
                                # Instant skip: initialize the next level immediately
                                level_num += 1
                                grid, painted, coins, px, py, vx, vy, p_color = init_level()
                                total_to_paint = sum(row.count(0) for row in grid)
                            else:
                                # Show the win screen
                                state = "WIN_SCREEN"

            # --- MOUSE CLICK LOGIC FOR THE WIN SCREEN BUTTON ---
            if event.type == pygame.MOUSEBUTTONDOWN and state == "WIN_SCREEN":
                if next_btn.collidepoint(event.pos):
                    level_num += 1
                    grid, painted, coins, px, py, vx, vy, p_color = init_level()
                    total_to_paint = sum(row.count(0) for row in grid)
                    state = "PLAYING"
        clock.tick(60)
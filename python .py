import pygame 
import random
import sys

pygame.init()

# Ekran ölçüləri
WIDTH = 420
HEIGHT = 620
GROUND_HEIGHT = 90

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")

clock = pygame.time.Clock()

# Rənglər
SKY_TOP = (78, 192, 247)
SKY_BOTTOM = (196, 240, 255)
CLOUD_WHITE = (255, 255, 255)

PIPE_GREEN = (92, 204, 68)
PIPE_DARK = (56, 145, 38)
PIPE_LIGHT = (145, 235, 115)

GROUND_TOP = (130, 214, 64)
GROUND_EARTH = (219, 190, 120)
GROUND_SHADOW = (176, 142, 78)

BIRD_BODY = (255, 214, 51)
BIRD_SHADE = (232, 165, 25)
BIRD_BEAK = (255, 115, 36)
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)

score_font = pygame.font.SysFont("arial", 52, bold=True)
info_font = pygame.font.SysFont("arial", 24, bold=True)
small_font = pygame.font.SysFont("arial", 18)

# Fizika və oyun parametrləri
GRAVITY = 0.95
JUMP_STRENGTH = -8.2
PIPE_WIDTH = 68
PIPE_GAP = 155
PIPE_SPEED = 3.0
PIPE_SPAWN_MS = 1450


def draw_sky_and_clouds(clouds):
    # Səma gradienti
    for y in range(HEIGHT - GROUND_HEIGHT):
        t = y / (HEIGHT - GROUND_HEIGHT)
        r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * t)
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

  # Buludlar
    for c in clouds:
        x, y, scale = c["x"], c["y"], c["scale"]
        r1 = int(22 * scale)
        r2 = int(28 * scale)
        pygame.draw.circle(screen, CLOUD_WHITE, (int(x), int(y)), r1)
        pygame.draw.circle(screen, CLOUD_WHITE, (int(x + r1), int(y - 5 * scale)), r2)
        pygame.draw.circle(screen, CLOUD_WHITE, (int(x + r1 * 2), int(y)), r1)
        pygame.draw.rect(
            screen,
            CLOUD_WHITE,
            (int(x), int(y), int(r1 * 2), int(r1)),
        )

def draw_pipe_pair(pipe):
    x = pipe["x"]
    gap_y = pipe["gap_y"]

    top_height = gap_y - PIPE_GAP // 2
    bottom_y = gap_y + PIPE_GAP // 2
    bottom_height = (HEIGHT - GROUND_HEIGHT) - bottom_y

    # Üst boru gövdəsi
    if top_height > 0:
        pygame.draw.rect(screen, PIPE_GREEN, (x, 0, PIPE_WIDTH, top_height))
        pygame.draw.rect(screen, PIPE_LIGHT, (x + 8, 0, 10, top_height))
        pygame.draw.rect(screen, PIPE_DARK, (x + PIPE_WIDTH - 12, 0, 12, top_height))
        pygame.draw.rect(screen, BLACK, (x, 0, PIPE_WIDTH, top_height), 2)

        # Üst boru başlığı
        cap_h = 26
        pygame.draw.rect(screen, PIPE_GREEN, (x - 5, top_height - cap_h, PIPE_WIDTH + 10, cap_h), border_radius=4)
        pygame.draw.rect(screen, BLACK, (x - 5, top_height - cap_h, PIPE_WIDTH + 10, cap_h), 2, border_radius=4)

    # Alt boru gövdəsi
    if bottom_height > 0:
        pygame.draw.rect(screen, PIPE_GREEN, (x, bottom_y, PIPE_WIDTH, bottom_height))
        pygame.draw.rect(screen, PIPE_LIGHT, (x + 8, bottom_y, 10, bottom_height))
        pygame.draw.rect(screen, PIPE_DARK, (x + PIPE_WIDTH - 12, bottom_y, 12, bottom_height))
        pygame.draw.rect(screen, BLACK, (x, bottom_y, PIPE_WIDTH, bottom_height), 2)

        # Alt boru başlığı
        cap_h = 26
        pygame.draw.rect(screen, PIPE_GREEN, (x - 5, bottom_y, PIPE_WIDTH + 10, cap_h), border_radius=4)
        pygame.draw.rect(screen, BLACK, (x - 5, bottom_y, PIPE_WIDTH + 10, cap_h), 2, border_radius=4)


def draw_ground(ground_offset):
    ground_y = HEIGHT - GROUND_HEIGHT

    # Torpaq hissəsi
    pygame.draw.rect(screen, GROUND_EARTH, (0, ground_y, WIDTH, GROUND_HEIGHT))

    # Yaşıl üst zolaq
    pygame.draw.rect(screen, GROUND_TOP, (0, ground_y, WIDTH, 22))
    pygame.draw.line(screen, BLACK, (0, ground_y), (WIDTH, ground_y), 3)
    pygame.draw.line(screen, PIPE_DARK, (0, ground_y + 22), (WIDTH, ground_y + 22), 2)

    # Hərəkət edən diaqonal zolaqlar
    stripe_w = 24
    start_x = -stripe_w * 2 + (ground_offset % stripe_w)
    for sx in range(int(start_x), WIDTH + stripe_w, stripe_w):
        pts = [
            (sx, ground_y + 3),
            (sx + 10, ground_y + 3),
            (sx + 2, ground_y + 19),
            (sx - 8, ground_y + 19),
        ]
        pygame.draw.polygon(screen, PIPE_LIGHT, pts)

    # Kiçik torpaq daşları
    for dx in range(20, WIDTH, 70):
        pygame.draw.circle(screen, GROUND_SHADOW, (dx, ground_y + 48), 4)
        pygame.draw.circle(screen, GROUND_SHADOW, (dx + 32, ground_y + 68), 3)


def draw_bird(x, y, vel_y, wing_up):
    # Quşun fırlanma bucağı
    angle = max(-25, min(70, vel_y * 4.5))
    bird_surf = pygame.Surface((54, 42), pygame.SRCALPHA)
    cx, cy = 27, 21
    # Gövdə
    pygame.draw.ellipse(bird_surf, BIRD_BODY, (6, 7, 36, 28))
    pygame.draw.ellipse(bird_surf, BIRD_SHADE, (8, 22, 32, 12))
    pygame.draw.ellipse(bird_surf, BLACK, (6, 7, 36, 28), 2)

    # Göz
    pygame.draw.circle(bird_surf, WHITE, (31, 16), 7)
    pygame.draw.circle(bird_surf, BLACK, (31, 16), 7, 2)
    pygame.draw.circle(bird_surf, BLACK, (33, 16), 3)

    # Dimdik
    pygame.draw.polygon(bird_surf, BIRD_BEAK, [(38, 20), (50, 23), (38, 27)])
    pygame.draw.polygon(bird_surf, BLACK, [(38, 20), (50, 23), (38, 27)], 2)

    # Qanad
    wing_y = 14 if wing_up else 21
    pygame.draw.ellipse(bird_surf, WHITE, (12, wing_y, 16, 10))
    pygame.draw.ellipse(bird_surf, BLACK, (12, wing_y, 16, 10), 2)

    rotated = pygame.transform.rotate(bird_surf, -angle)
    rect = rotated.get_rect(center=(int(x), int(y)))
    screen.blit(rotated, rect)


def draw_text_centered(text, font, color, y, shadow=True):
    if shadow:
        sh = font.render(text, True, BLACK)
        screen.blit(sh, (WIDTH // 2 - sh.get_width() // 2 + 2, y + 2))
    surf = font.render(text, True, color)
    screen.blit(surf, (WIDTH // 2 - surf.get_width() // 2, y))


def reset_state():
    return {
        "bird_x": 115,
        "bird_y": 250,
        "vel_y": 0,
        "pipes": [],
        "score": 0,
        "state": "READY",  # READY, PLAYING, GAME_OVER
    }


clouds = [
    {"x": 40, "y": 95, "scale": 1.0, "speed": 0.35},
    {"x": 210, "y": 145, "scale": 0.8, "speed": 0.25},
    {"x": 340, "y": 80, "scale": 1.1, "speed": 0.4},
]

data = reset_state()
best_score = 0
ground_offset = 0
last_pipe_time = pygame.time.get_ticks()

while True:
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        jump_pressed = (
            event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
        ) or (
            event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        )

        if jump_pressed:
            if data["state"] == "READY":
                data["state"] = "PLAYING"
                data["vel_y"] = JUMP_STRENGTH
                last_pipe_time = now
            elif data["state"] == "PLAYING":
                data["vel_y"] = JUMP_STRENGTH
            elif data["state"] == "GAME_OVER":
                data = reset_state()
                last_pipe_time = now

    # Yeniləmə məntiqi
    for c in clouds:
        c["x"] -= c["speed"]
        if c["x"] < -90:
            c["x"] = WIDTH + 50

    if data["state"] != "GAME_OVER":
        ground_offset -= PIPE_SPEED

    if data["state"] == "READY":
        # Hazırlıq rejimində quş yumşaq yuxarı-aşağı üzür
        data["bird_y"] = 250 + pygame.math.Vector2(0, 8).rotate(now * 0.25).y

    elif data["state"] == "PLAYING":
        data["vel_y"] += GRAVITY
        data["bird_y"] += data["vel_y"]

        # Yeni borular yaratmaq
        if now - last_pipe_time >= PIPE_SPAWN_MS:
            gap_y = random.randint(135, HEIGHT - GROUND_HEIGHT - 135)
            data["pipes"].append({
                "x": WIDTH + 10,
                "gap_y": gap_y,
                "passed": False,
            })
            last_pipe_time = now

        # Toqquşma üçün quşun dairəsi
        bird_rect = pygame.Rect(
            data["bird_x"] - 14,
            data["bird_y"] - 12,
            28,
            24,
        )

        # Tavan və yer yoxlanışı
        if data["bird_y"] - 14 < 0:
            data["bird_y"] = 14
            data["vel_y"] = 0

        if bird_rect.bottom >= HEIGHT - GROUND_HEIGHT:
            bird_rect.bottom = HEIGHT - GROUND_HEIGHT
            data["bird_y"] = bird_rect.bottom - 12
            data["state"] = "GAME_OVER"
            best_score = max(best_score, data["score"])

        # Boruları hərəkət etdirmək və xal saymaq
        for pipe in data["pipes"]:
            pipe["x"] -= PIPE_SPEED

            if not pipe["passed"] and pipe["x"] + PIPE_WIDTH < data["bird_x"]:
                pipe["passed"] = True
                data["score"] += 1

            top_rect = pygame.Rect(
                pipe["x"] - 5,
                0,
                PIPE_WIDTH + 10,
                pipe["gap_y"] - PIPE_GAP // 2,
            )
            bottom_rect = pygame.Rect(
                pipe["x"] - 5,
                pipe["gap_y"] + PIPE_GAP // 2,
                PIPE_WIDTH + 10,
                (HEIGHT - GROUND_HEIGHT) - (pipe["gap_y"] + PIPE_GAP // 2),
            )

            if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
                data["state"] = "GAME_OVER"
                best_score = max(best_score, data["score"])

        data["pipes"] = [p for p in data["pipes"] if p["x"] > -PIPE_WIDTH - 20]

    elif data["state"] == "GAME_OVER":
        # Oyundankənar quş yerə düşsün
        if data["bird_y"] + 12 < HEIGHT - GROUND_HEIGHT:
            data["vel_y"] += GRAVITY
            data["bird_y"] = min(data["bird_y"] + data["vel_y"], HEIGHT - GROUND_HEIGHT - 12)

    # Çəkmə hissəsi
    draw_sky_and_clouds(clouds)

    for pipe in data["pipes"]:
        draw_pipe_pair(pipe)

    draw_ground(ground_offset)

    wing_up = (now // 120) % 2 == 0 and data["state"] != "GAME_OVER"
    draw_bird(data["bird_x"], data["bird_y"], data["vel_y"], wing_up)

    # Xal və mesajlar
    if data["state"] == "READY":
        draw_text_centered("FLAPPY BIRD", score_font, WHITE, 110)
        draw_text_centered("SPACE or just Click", info_font, WHITE, 180)
    elif data["state"] == "PLAYING":
        draw_text_centered(str(data["score"]), score_font, WHITE, 45)
    elif data["state"] == "GAME_OVER":
        # Panel
        panel = pygame.Rect(65, 165, WIDTH - 130, 210)
        pygame.draw.rect(screen, (245, 232, 195), panel, border_radius=12)
        pygame.draw.rect(screen, BLACK, panel, 3, border_radius=12)

        draw_text_centered("GAME OVER", info_font, (210, 55, 45), 185, shadow=False)
        draw_text_centered(f"Score: {data['score']}", info_font, BLACK, 230, shadow=False)
        draw_text_centered(f"The Best: {best_score}", info_font, BLACK, 265, shadow=False)
        draw_text_centered("Restart SPACE / Click", small_font, (70, 70, 70), 325, shadow=False)

    pygame.display.flip()
    clock.tick(60)

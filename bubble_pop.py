import pygame
import random
import math

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bubble Pop")
clock = pygame.time.Clock()

# ── COLORS ──────────────────────────────────────────────
BG         = (10, 10, 30)
WHITE      = (255, 255, 255)
GRAY       = (180, 180, 180)

BUBBLE_COLORS = [
    (255, 100, 150),
    (100, 200, 255),
    (150, 255, 150),
    (255, 180, 80),
    (200, 130, 255),
    (80,  255, 220),
]

font_big   = pygame.font.SysFont("Arial", 56, bold=True)
font_med   = pygame.font.SysFont("Arial", 32)
font_small = pygame.font.SysFont("Arial", 20)

# ── PARTICLE ────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color):
        angle      = random.uniform(0, 2 * math.pi)
        speed      = random.uniform(2, 6)
        self.x     = float(x)
        self.y     = float(y)
        self.dx    = math.cos(angle) * speed
        self.dy    = math.sin(angle) * speed
        self.r     = random.randint(4, 10)
        self.color = color
        self.alpha = 255

    def update(self):
        self.x    += self.dx
        self.y    += self.dy
        self.dy   += 0.1
        self.alpha -= 8

    def is_alive(self):
        return self.alpha > 0

    def draw(self, surface):
        if self.alpha <= 0:
            return
        s = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        r, g, b = self.color
        pygame.draw.circle(s, (r, g, b, int(self.alpha)), (self.r, self.r), self.r)
        surface.blit(s, (int(self.x - self.r), int(self.y - self.r)))

# ── BUBBLE ──────────────────────────────────────────────
class Bubble:
    def __init__(self, level=1):
        self.radius = random.randint(25, 50)
        self.x      = float(random.randint(self.radius, WIDTH - self.radius))
        self.y      = float(HEIGHT + self.radius)
        self.speed  = random.uniform(0.8, 1.5) + level * 0.1
        self.color  = random.choice(BUBBLE_COLORS)
        self.wobble = random.uniform(0, 2 * math.pi)
        self.points = self.radius // 8 + 1

    def update(self):
        self.y      -= self.speed
        self.wobble += 0.05
        self.x      += math.sin(self.wobble) * 0.5

    def is_offscreen(self):
        return self.y < -self.radius

    def clicked(self, mx, my):
        dist = math.hypot(self.x - mx, self.y - my)
        return dist < self.radius

    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        r, g, b = self.color

        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.circle(s, (r, g, b, 180), (cx, cy), self.radius)
        pygame.draw.circle(s, (255, 255, 255, 130),
                           (cx - self.radius // 4, cy - self.radius // 4),
                           self.radius // 4)
        pygame.draw.circle(s, (255, 255, 255, 60), (cx, cy), self.radius, 2)
        surface.blit(s, (0, 0))

        lbl = font_small.render(f"+{self.points}", True, WHITE)
        surface.blit(lbl, lbl.get_rect(center=(cx, cy)))

# ── GAME ────────────────────────────────────────────────
def run_game():
    bubbles        = []
    particles      = []
    score          = 0
    lives          = 3
    level          = 1
    spawn_timer    = 0
    spawn_interval = 80

    while True:
        clock.tick(60)

        click_pos = None
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
            if event.type == pygame.MOUSEBUTTONDOWN:
                click_pos = event.pos  # mouse click position

        # Spawn
        spawn_timer += 1
        if spawn_timer >= spawn_interval:
            bubbles.append(Bubble(level))
            spawn_timer    = 0
            spawn_interval = max(30, 80 - level * 7)

        level = score // 15 + 1

        # Update + check clicks
        popped = []
        for b in bubbles:
            b.update()

            if click_pos and b.clicked(*click_pos):
                # clicked on this bubble — pop it!
                popped.append(b)
                score += b.points
                for _ in range(20):
                    particles.append(Particle(b.x, b.y, b.color))

            elif b.is_offscreen():
                # escaped — lose a life
                popped.append(b)
                lives -= 1

        bubbles = [b for b in bubbles if b not in popped]

        for p in particles:
            p.update()
        particles = [p for p in particles if p.is_alive()]

        if lives <= 0:
            return show_game_over(score)

        # ── DRAW ────────────────────────────────────────
        screen.fill(BG)

        # Starfield
        random.seed(42)
        for _ in range(80):
            sx = random.randint(0, WIDTH)
            sy = random.randint(0, HEIGHT)
            pygame.draw.circle(screen, (60, 60, 80), (sx, sy), 1)
        random.seed()

        for b in bubbles:
            b.draw(screen)

        for p in particles:
            p.draw(screen)

        # Cursor — show a little pin
        mx, my = pygame.mouse.get_pos()
        pygame.draw.circle(screen, WHITE, (mx, my), 6)
        pygame.draw.circle(screen, (255, 80, 80), (mx, my), 4)

        # HUD
        pygame.draw.rect(screen, (20, 20, 40), (0, 0, WIDTH, 52))
        score_lbl = font_med.render(f"Score: {score}", True, WHITE)
        level_lbl = font_small.render(f"Level {level}", True, (180, 220, 255))
        esc_hint  = font_small.render("ESC = menu", True, (70, 70, 90))
        screen.blit(score_lbl, (10, 10))
        screen.blit(level_lbl, level_lbl.get_rect(center=(WIDTH // 2, 28)))
        screen.blit(esc_hint,  (WIDTH - esc_hint.get_width() - 10, 30))

        # Lives as hearts
        for i in range(lives):
            lbl = font_med.render("♥", True, (255, 80, 100))
            screen.blit(lbl, (WIDTH - 40 - i * 35, 8))

        pygame.display.flip()

# ── GAME OVER ───────────────────────────────────────────
def show_game_over(score):
    while True:
        screen.fill(BG)
        t = font_big.render("Game Over!", True, (255, 100, 100))
        s = font_med.render(f"Score: {score}", True, WHITE)
        h = font_small.render("R = play again     ESC = menu", True, GRAY)
        screen.blit(t, t.get_rect(center=(WIDTH // 2, 210)))
        screen.blit(s, s.get_rect(center=(WIDTH // 2, 300)))
        screen.blit(h, h.get_rect(center=(WIDTH // 2, 390)))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:      return "game"
                if event.key == pygame.K_ESCAPE: return "menu"
        clock.tick(60)

# ── MENU ────────────────────────────────────────────────
def draw_menu():
    screen.fill(BG)

    title = font_big.render("Bubble Pop!", True, (100, 200, 255))
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 130)))

    desc = font_small.render("Click on bubbles to pop them before they escape!", True, GRAY)
    screen.blit(desc, desc.get_rect(center=(WIDTH // 2, 210)))

    for i, color in enumerate(BUBBLE_COLORS):
        cx = 120 + i * 100
        cy = 320
        r, g, b = color
        s = pygame.Surface((90, 90), pygame.SRCALPHA)
        pygame.draw.circle(s, (r, g, b, 180), (45, 45), 40)
        pygame.draw.circle(s, (255, 255, 255, 120), (33, 32), 12)
        pygame.draw.circle(s, (255, 255, 255, 60),  (45, 45), 40, 2)
        screen.blit(s, (cx - 45, cy - 45))

    start = font_med.render("Press SPACE to Start", True, WHITE)
    screen.blit(start, start.get_rect(center=(WIDTH // 2, 440)))

    hint = font_small.render("Each missed bubble costs a life  |  3 lives total", True, (100, 100, 130))
    screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 500)))

    pygame.display.flip()

# ── MAIN ────────────────────────────────────────────────
def main():
    state = "menu"
    while True:
        if state == "menu":
            draw_menu()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        state = "game"
            clock.tick(60)

        elif state == "game":
            state = run_game()

main()
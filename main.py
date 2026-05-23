import pygame
import random
import sys

# Flappy Bird-like game built with pygame.
# Controls:
# - Space / Up arrow / Left mouse click: flap
# - R: restart after game over
# - Esc or window close: quit

WIDTH = 400
HEIGHT = 600
FPS = 60
PIPE_WIDTH = 70
PIPE_GAP = 180
PIPE_SPEED = 3
BIRD_RADIUS = 16
GRAVITY = 0.45
FLAP_STRENGTH = -9
MAX_DROP_SPEED = 10
SPAWN_PIPE_EVENT = pygame.USEREVENT + 1
PIPE_INTERVAL_MS = 1500

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
SKY_BLUE = (135, 206, 235)
GREEN = (80, 180, 70)
DARK_GREEN = (40, 120, 40)
YELLOW = (255, 215, 0)
RED = (220, 50, 50)


class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity = 0
        self.angle = 0
        self.radius = BIRD_RADIUS
        self.rect = pygame.Rect(x - self.radius, y - self.radius, self.radius * 2, self.radius * 2)

    def flap(self):
        self.velocity = FLAP_STRENGTH

    def update(self):
        self.velocity += GRAVITY
        if self.velocity > MAX_DROP_SPEED:
            self.velocity = MAX_DROP_SPEED
        self.y += self.velocity
        self.rect.y = int(self.y - self.radius)
        self.angle = max(-30, min(90, -self.velocity * 3))

    def draw(self, surface):
        # Draw simple bird circle with eye
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.radius)
        eye_pos = (int(self.x + self.radius * 0.3), int(self.y - self.radius * 0.3))
        pygame.draw.circle(surface, BLACK, eye_pos, 4)
        beak = [
            (self.x + self.radius, self.y),
            (self.x + self.radius + 12, self.y - 6),
            (self.x + self.radius + 12, self.y + 6),
        ]
        pygame.draw.polygon(surface, RED, beak)

    def get_mask(self):
        return pygame.mask.from_surface(pygame.Surface((1, 1)))


class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = PIPE_WIDTH
        self.gap_height = PIPE_GAP
        self.top_height = random.randint(70, HEIGHT - 220)
        self.bottom_y = self.top_height + self.gap_height
        self.passed = False

    def update(self):
        self.x -= PIPE_SPEED

    def draw(self, surface):
        top_rect = pygame.Rect(int(self.x), 0, self.width, self.top_height)
        bottom_rect = pygame.Rect(int(self.x), int(self.bottom_y), self.width, HEIGHT - int(self.bottom_y))
        pygame.draw.rect(surface, GREEN, top_rect)
        pygame.draw.rect(surface, GREEN, bottom_rect)
        pygame.draw.rect(surface, DARK_GREEN, top_rect, 5)
        pygame.draw.rect(surface, DARK_GREEN, bottom_rect, 5)

    def collides_with(self, bird):
        bird_rect = bird.rect
        top_rect = pygame.Rect(int(self.x), 0, self.width, self.top_height)
        bottom_rect = pygame.Rect(int(self.x), int(self.bottom_y), self.width, HEIGHT - int(self.bottom_y))
        return bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect)

    def off_screen(self):
        return self.x + self.width < 0


def draw_background(surface):
    surface.fill(SKY_BLUE)
    pygame.draw.rect(surface, (205, 133, 63), (0, HEIGHT - 100, WIDTH, 100))
    for i in range(5):
        pygame.draw.circle(surface, (255, 255, 255), (80 + i * 70, 100), 25)
        pygame.draw.circle(surface, (255, 255, 255), (40 + i * 70, 150), 18)


def draw_text(surface, text, size, x, y, color=WHITE):
    font = pygame.font.SysFont("arial", size, bold=True)
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=(x, y))
    surface.blit(rendered, rect)


def reset_game():
    bird = Bird(WIDTH * 0.25, HEIGHT * 0.5)
    pipes = [Pipe(WIDTH + 50), Pipe(WIDTH + 50 + WIDTH // 2)]
    score = 0
    game_over = False
    return bird, pipes, score, game_over


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Flappy Bird Clone")
    clock = pygame.time.Clock()
    pygame.time.set_timer(SPAWN_PIPE_EVENT, PIPE_INTERVAL_MS)

    bird, pipes, score, game_over = reset_game()
    started = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP):
                    if game_over:
                        bird, pipes, score, game_over = reset_game()
                        started = False
                    else:
                        bird.flap()
                        started = True
                if event.key == pygame.K_r and game_over:
                    bird, pipes, score, game_over = reset_game()
                    started = False
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_over:
                    bird, pipes, score, game_over = reset_game()
                    started = False
                else:
                    bird.flap()
                    started = True

            if event.type == SPAWN_PIPE_EVENT and not game_over and started:
                pipes.append(Pipe(WIDTH + 10))

        if not game_over and started:
            bird.update()
            for pipe in pipes:
                pipe.update()
                if not pipe.passed and pipe.x + PIPE_WIDTH < bird.x:
                    pipe.passed = True
                    score += 1
            pipes = [pipe for pipe in pipes if not pipe.off_screen()]

            if bird.y - bird.radius <= 0 or bird.y + bird.radius >= HEIGHT - 100:
                game_over = True

            for pipe in pipes:
                if pipe.collides_with(bird):
                    game_over = True
                    break

        draw_background(screen)
        for pipe in pipes:
            pipe.draw(screen)
        bird.draw(screen)

        draw_text(screen, f"Score: {score}", 32, WIDTH // 2, 40)

        if not started:
            draw_text(screen, "Press SPACE or click to flap", 22, WIDTH // 2, HEIGHT // 2)
            draw_text(screen, "Avoid the pipes and stay alive!", 20, WIDTH // 2, HEIGHT // 2 + 30)

        if game_over:
            draw_text(screen, "Game Over", 48, WIDTH // 2, HEIGHT // 2 - 40, color=RED)
            draw_text(screen, "Press R or click to restart", 24, WIDTH // 2, HEIGHT // 2 + 20)
            draw_text(screen, "Esc to quit", 20, WIDTH // 2, HEIGHT // 2 + 55)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()

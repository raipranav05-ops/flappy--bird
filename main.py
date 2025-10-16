import pygame
import sys
import random

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 400, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")

# Load images
BG = pygame.image.load(r"C:\Users\dell\Desktop\Flappy Bird\Gallery\Photos\background.png.jpg")
ORIG_BIRD = pygame.image.load(r"C:\Users\dell\Desktop\Flappy Bird\Gallery\Photos\bird.png.png")
BIRD = pygame.transform.scale(ORIG_BIRD, (40, 30))
PIPE = pygame.image.load(r"C:\Users\dell\Desktop\Flappy Bird\Gallery\Photos\pipe.png.png")
PIPE_INV = pygame.transform.flip(PIPE, False, True)
GROUND = pygame.image.load(r"C:\Users\dell\Desktop\Flappy Bird\Gallery\Photos\ground.png")

# Game variable
GRAVITY = 0.25
bird_movement = 0
bird_rect = BIRD.get_rect(center=(100, 250))
pipes = []
frames_since_start = 0
score = 0
scored_pipes = set()
font = pygame.font.SysFont('Arial', 32)

def create_pipe():
    gap = 180  # Increased gap for easier passage
    height = random.randint(180, 380)
    # Create rects that are slightly smaller than the visible image size
    # Calculate the exact position and size for tight fit
    # Make pipe rectangles slightly narrower for more forgiving collision
    # Make pipe rectangles 10 pixels slimmer and center them
    slim_w = 10
    bottom_x = 500 - PIPE.get_width() // 2 + slim_w // 2
    bottom_y = height
    bottom_pipe_rect = pygame.Rect(bottom_x, bottom_y, PIPE.get_width() - slim_w, PIPE.get_height())

    top_x = 500 - PIPE_INV.get_width() // 2 + slim_w // 2
    top_y = height - gap - PIPE_INV.get_height()
    top_pipe_rect = pygame.Rect(top_x, top_y, PIPE_INV.get_width() - slim_w, PIPE_INV.get_height())

    return bottom_pipe_rect, top_pipe_rect

def move_pipes(pipes):
    new_pipes = []
    for pipe in pipes:
        pipe.centerx -= 3
        if pipe.right > 0:
            new_pipes.append(pipe)
    return new_pipes

def draw_pipes(pipes):
    for i, pipe in enumerate(pipes):
        if i % 2 == 0:
            SCREEN.blit(PIPE, pipe)
        else:
            SCREEN.blit(PIPE_INV, pipe)

def check_collision(pipes):
    # Only check collision with pipes that are close to the bird
    for i, pipe in enumerate(pipes):
        # Only check pipes that are visible on screen
        if pipe.right > 0 and pipe.left < WIDTH:
            if bird_rect.colliderect(pipe):
                if i % 2 == 0:
                    print(f"Game Over: Collided with bottom pipe at x={pipe.centerx}, y={pipe.centery}")
                else:
                    print(f"Game Over: Collided with top pipe at x={pipe.centerx}, y={pipe.centery}")
                return False
    # Game over only if bird gets very close to top or bottom
    if bird_rect.top <= 10:
        print(f"Game Over: Bird too close to top (top={bird_rect.top})")
        return False
    if bird_rect.bottom >= 490:
        print(f"Game Over: Bird too close to bottom (bottom={bird_rect.bottom})")
        return False
    return True

def display_score(score):
    score_surface = font.render(f'Score: {score}', True, (255,255,255))
    SCREEN.blit(score_surface, (10, 10))

# Main game loop
clock = pygame.time.Clock()
SPAWNPIPE = pygame.USEREVENT
pygame.time.set_timer(SPAWNPIPE, 1200)
running = True

try:
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    bird_movement = -6
            # Delay first pipe spawn for 1 second (60 frames)
            if event.type == SPAWNPIPE and frames_since_start > 60:
                pipes.extend(create_pipe())

        bird_movement += GRAVITY
        bird_rect.centery += int(bird_movement)
        pipes = move_pipes(pipes)

        SCREEN.blit(BG, (0,0))
        draw_pipes(pipes)
        SCREEN.blit(BIRD, bird_rect)
        SCREEN.blit(GROUND, (0,500))
        display_score(score)

        # Only check collision after 30 frames to avoid instant game over
        if frames_since_start > 30 and not check_collision(pipes):
            # Game Over logic
            game_over_font = pygame.font.SysFont('Arial', 48)
            game_over_surface = game_over_font.render('Game Over', True, (255, 0, 0))
            SCREEN.blit(game_over_surface, (WIDTH//2 - game_over_surface.get_width()//2, HEIGHT//2 - game_over_surface.get_height()//2))
            pygame.display.update()
            # Wait for key press before closing
            waiting = True
            while waiting:
                pygame.event.pump()
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN:
                        waiting = False
                pygame.time.wait(10)
            running = False

        # Score logic: increment when bird passes a bottom pipe (one by one)
        for i in range(0, len(pipes), 2):  # bottom pipes are at even indices
            pipe = pipes[i]
            pipe_id = id(pipe)
            # Score only if bird just crossed the pipe (centerx) and not already scored
            if pipe.centerx < bird_rect.centerx and pipe_id not in scored_pipes:
                score += 1
                scored_pipes.add(pipe_id)

        pygame.display.update()
        clock.tick(60)
        frames_since_start += 1
except Exception as e:
    print('An error occurred:', e)
    input('Press Enter to exit...')


# snake_game_project_final.py
# import the required modules for the game
import pygame
import random
import sys
import os

# Ask for name FIRST in terminal, before anything pygame-related launches
player_name = ""
while player_name.strip() == "":
    player_name = input("Enter your name: ")
player_name = player_name.strip().title()  # string manipulation: capitalize

# ─────────────────────────────────────────────
# CONSTANTS (descriptive variable names)
# ─────────────────────────────────────────────
CELL     = 30           # pixel size of each grid cell
COLS     = 20           # number of columns
ROWS     = 20           # number of rows
WIDTH    = COLS * CELL  # total screen width
HEIGHT   = ROWS * CELL  # total screen height
FPS      = 8            # frames per second (game speed)
BG_IMAGE = "greenbackground.jpg"  # background image filename

# Color palette
WHITE = (255, 255, 255)
BLACK = (0,   0,   0)
RED   = (220, 20,  60)
GOLD  = (255, 215, 0)

# ─────────────────────────────────────────────
# PYGAME SETUP (after input so window opens after name is entered)
# ─────────────────────────────────────────────
pygame.init()
screen   = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(f"Snake  •  {player_name}")
font     = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 52)
tick     = pygame.time.Clock()

# Load apple image for HUD icon
apple_img = pygame.image.load("appleimageforsnake.png").convert_alpha()
apple_img = pygame.transform.scale(apple_img, (24, 24))  # resize to fit HUD

# ─────────────────────────────────────────────
# LOAD BACKGROUND IMAGE
# ─────────────────────────────────────────────
def load_background(path, width, height):
    """Load a jpg/png background and scale it to fit the game window."""
    if os.path.exists(path):
        img = pygame.image.load(path).convert()
        return pygame.transform.scale(img, (width, height))
    else:
        # Fallback: dark green gradient if file not found
        surf = pygame.Surface((width, height))
        for y in range(height):
            shade = int(20 + (y / height) * 40)
            pygame.draw.line(surf, (0, shade, 0), (0, y), (width, y))
        return surf

background = load_background(BG_IMAGE, WIDTH, HEIGHT)

# ─────────────────────────────────────────────
# GAME STATE
# ─────────────────────────────────────────────
def reset_game():
    """Return a fresh game state dictionary."""
    start_x, start_y = COLS // 2, ROWS // 2
    return {
        "snake":     [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)],
        "direction": (1, 0),   # moving right
        "score":     0,
        "game_over": False,
        "food":      None,
    }

# ─────────────────────────────────────────────
# FUNCTIONS
# ─────────────────────────────────────────────
def place_food(snake_body):
    """Place food at a random cell not occupied by the snake."""
    while True:
        pos = (random.randrange(COLS), random.randrange(ROWS))
        if pos not in snake_body:
            return pos

def move_snake(snake_body, direction, grow=False):
    """Move snake in direction. Returns (new_snake, collided)."""
    head_x, head_y = snake_body[0]  # list indexing: get head
    dx, dy = direction
    new_head = (head_x + dx, head_y + dy)

    # Wall collision check
    if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
        return snake_body, True

    # Self collision check using list indexing
    if new_head in snake_body[:-1]:
        return snake_body, True

    new_body = [new_head] + snake_body[:-1] if not grow else [new_head] + snake_body
    return new_body, False

def draw_snake(surface, snake_body, direction):
    """Draw a simple black snake with two white eyes on the head."""
    for i, (col, row) in enumerate(snake_body):
        rect = pygame.Rect(col * CELL + 2, row * CELL + 2, CELL - 4, CELL - 4)
        pygame.draw.rect(surface, BLACK, rect, border_radius=4)

        # Draw eyes on head only (list indexing: i == 0 is head)
        if i == 0:
            dx, dy = direction
            cx = col * CELL + CELL // 2
            cy = row * CELL + CELL // 2

            # Position eyes based on movement direction
            if dx == 1:    eye1, eye2 = (cx+6, cy-5), (cx+6, cy+5)
            elif dx == -1: eye1, eye2 = (cx-6, cy-5), (cx-6, cy+5)
            elif dy == -1: eye1, eye2 = (cx-5, cy-6), (cx+5, cy-6)
            else:          eye1, eye2 = (cx-5, cy+6), (cx+5, cy+6)

            pygame.draw.circle(surface, WHITE, eye1, 3)
            pygame.draw.circle(surface, WHITE, eye2, 3)

def draw_food(surface, food_pos):
    """Draw the food as a red circle."""
    fx, fy = food_pos
    cx, cy = fx * CELL + CELL // 2, fy * CELL + CELL // 2
    pygame.draw.circle(surface, RED, (cx, cy), CELL // 2 - 2)

def draw_hud(surface, score, player, font_obj):
    """Draw HUD bar with apple image icon and player name + score."""
    bar = pygame.Surface((WIDTH, 30), pygame.SRCALPHA)
    bar.fill((0, 0, 0, 130))
    surface.blit(bar, (0, 0))
    # Draw apple icon
    surface.blit(apple_img, (10, 3))
    # String manipulation: build label with score and player name
    label = f"x{score}    {player}"
    text  = font_obj.render(label, True, GOLD)
    surface.blit(text, (38, 5))

def draw_game_over(surface, score, player, font_obj, big_font_obj):
    """Draw game over overlay with final score."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    surface.blit(overlay, (0, 0))
    # String manipulation: personalised game over message
    title   = big_font_obj.render(f"Game Over, {player}!", True, RED)
    result  = font_obj.render(f"Apples eaten: {score}", True, WHITE)
    restart = font_obj.render("Press R to restart  |  Q to quit", True, GOLD)
    surface.blit(title,   (WIDTH // 2 - title.get_width()   // 2, HEIGHT // 2 - 70))
    surface.blit(result,  (WIDTH // 2 - result.get_width()  // 2, HEIGHT // 2))
    surface.blit(restart, (WIDTH // 2 - restart.get_width() // 2, HEIGHT // 2 + 45))

# ─────────────────────────────────────────────
# INITIALIZE STATE
# ─────────────────────────────────────────────
state = reset_game()
state["food"] = place_food(state["snake"])

# ─────────────────────────────────────────────
# MAIN LOOP (responds to events)
# ─────────────────────────────────────────────
while True:
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            # Direction controls — arrow keys and WASD
            if not state["game_over"]:
                if event.key in (pygame.K_UP, pygame.K_w)    and state["direction"] != (0,  1):
                    state["direction"] = (0, -1)
                if event.key in (pygame.K_DOWN, pygame.K_s)  and state["direction"] != (0, -1):
                    state["direction"] = (0,  1)
                if event.key in (pygame.K_LEFT, pygame.K_a)  and state["direction"] != (1,  0):
                    state["direction"] = (-1, 0)
                if event.key in (pygame.K_RIGHT, pygame.K_d) and state["direction"] != (-1, 0):
                    state["direction"] = (1,  0)

            # Restart or quit after game over
            if state["game_over"]:
                if event.key == pygame.K_r:
                    state = reset_game()
                    state["food"] = place_food(state["snake"])
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()

    # Update snake movement and scoring
    if not state["game_over"]:
        next_head = (state["snake"][0][0] + state["direction"][0],
                     state["snake"][0][1] + state["direction"][1])
        will_grow = (next_head == state["food"])

        state["snake"], collided = move_snake(state["snake"], state["direction"], grow=will_grow)

        if will_grow:
            state["score"] += 1
            state["food"] = place_food(state["snake"])  # new food position

        if collided:
            state["game_over"] = True

    # Draw everything
    screen.blit(background, (0, 0))                          # background image
    draw_food(screen, state["food"])                         # apple food
    draw_snake(screen, state["snake"], state["direction"])   # black snake with eyes
    draw_hud(screen, state["score"], player_name, font)      # HUD with apple icon

    if state["game_over"]:
        draw_game_over(screen, state["score"], player_name, font, big_font)

    pygame.display.flip()
    tick.tick(FPS)
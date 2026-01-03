import os
import time
import random

# Basic setup for clearing screen (works on most systems)
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

# Game board dimensions
BOARD_WIDTH = 40
BOARD_HEIGHT = 20

# Player spaceship
player_x = BOARD_WIDTH // 2
player_y = BOARD_HEIGHT - 2 # Near the bottom

# Bullets (list of [x, y] positions)
bullets = []

# Enemies (list of [x, y] positions)
enemies = [[5, 2], [15, 3], [25, 4]]

score = 0
game_over = False

while not game_over:
    clear_screen()

    # Create an empty board
    board = [[' ' for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]

    # Place player
    board[player_y][player_x] = '^'

    # Place bullets
    for bullet in bullets:
        if 0 <= bullet[0] < BOARD_HEIGHT and 0 <= bullet[1] < BOARD_WIDTH:
            board[bullet[0]][bullet[1]] = '|'

    # Place enemies
    for enemy in enemies:
        if 0 <= enemy[0] < BOARD_HEIGHT and 0 <= enemy[1] < BOARD_WIDTH:
            board[enemy[0]][enemy[1]] = 'V'

    # Draw the board
    for row in board:
        print("".join(row))

    print(f"Score: {score}")

    # --- Handle Input (Simplified - will block) ---
    # For actual real-time, you'd need a non-blocking input method
    # and possibly threading for concurrent input/game updates.
    # This example assumes you press a key and then Enter.
    # In a proper real-time console game, you'd constantly check for key presses.
    # For demonstration, we'll just have the ship move left/right and shoot.
    try:
        command = input("Move (a/d) or Shoot (s) or Quit (q): ").lower()
        if command == 'a':
            player_x = max(0, player_x - 1)
        elif command == 'd':
            player_x = min(BOARD_WIDTH - 1, player_x + 1)
        elif command == 's':
            bullets.append([player_y - 1, player_x]) # Bullet starts above ship
        elif command == 'q':
            game_over = True
    except EOFError: # Handles Ctrl+D/Z on some systems
        game_over = True


    # --- Update Game State ---

    # Move bullets up
    new_bullets = []
    for bullet in bullets:
        bullet[0] -= 1 # Move up
        if bullet[0] >= 0: # Keep if still on screen
            new_bullets.append(bullet)
    bullets = new_bullets

    # Move enemies down
    new_enemies = []
    for enemy in enemies:
        enemy[0] += 1 # Move down
        if enemy[0] < BOARD_HEIGHT: # Keep if still on screen
            new_enemies.append(enemy)
        else:
            # Enemy reached bottom, player loses a life (add lives logic)
            pass
    enemies = new_enemies

    # Collision detection (bullet hitting enemy)
    bullets_to_remove = []
    enemies_to_remove = []

    for b_idx, bullet in enumerate(bullets):
        for e_idx, enemy in enumerate(enemies):
            if bullet[0] == enemy[0] and bullet[1] == enemy[1]:
                score += 10
                bullets_to_remove.append(b_idx)
                enemies_to_remove.append(e_idx)
                break # Bullet can only hit one enemy

    # Remove hit bullets and enemies (iterate backwards to avoid index issues)
    for idx in sorted(bullets_to_remove, reverse=True):
        if 0 <= idx < len(bullets): # Check if index is valid
            bullets.pop(idx)
    for idx in sorted(enemies_to_remove, reverse=True):
        if 0 <= idx < len(enemies): # Check if index is valid
            enemies.pop(idx)

    # Spawn new enemies (very basic, you'd make this more sophisticated)
    if len(enemies) < 3:
        # Avoid spawning directly on player
        spawn_x = random.randint(0, BOARD_WIDTH - 1)
        if spawn_x != player_x:
            enemies.append([0, spawn_x])


    time.sleep(0.1) # Control game speed

print("Game Over! Final Score:", score)
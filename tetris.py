import os
import subprocess
import pygame
import random
import sys
import traceback # Import traceback for detailed error logging

# Initialize Pygame
pygame.init()

# --- Game Constants ---
SCREEN_WIDTH = 300
SCREEN_HEIGHT = 600
GRID_SIZE = 30
PLAY_WIDTH = 10 * GRID_SIZE  # 10 blocks wide
PLAY_HEIGHT = 20 * GRID_SIZE # 20 blocks high
TOP_LEFT_X = (SCREEN_WIDTH - PLAY_WIDTH) // 2
TOP_LEFT_Y = SCREEN_HEIGHT - PLAY_HEIGHT - 50 # Adjusted for a small buffer at the bottom

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)

# Tetromino Shapes (S, Z, I, O, J, L, T)
S_SHAPE = [['.00.',
            '00..',
            '....',
            '....'],
           ['.0..',
            '.00.',
            '..0.',
            '....']]

Z_SHAPE = [['00..',
            '.00.',
            '....',
            '....'],
           ['..0.',
            '.00.',
            '.0..',
            '....']]

I_SHAPE = [['.0..',
            '.0..',
            '.0..',
            '.0..'],
           ['....',
            '0000',
            '....',
            '....']]

O_SHAPE = [['.00.',
            '.00.',
            '....',
            '....']]

J_SHAPE = [['.0..',
            '.000',
            '....',
            '....'],
           ['.00.',
            '.0..',
            '.0..',
            '....'],
           ['....',
            '000.',
            '..0.',
            '....'],
           ['..0.',
            '..0.',
            '.00.',
            '....']]

L_SHAPE = [['..0.',
            '000.',
            '....',
            '....'],
           ['.0..',
            '.0..',
            '.00.',
            '....'],
           ['....',
            '000.',
            '0...',
            '....'],
           ['.00.',
            '..0.',
            '..0.',
            '....']]

T_SHAPE = [['.0..',
            '000.',
            '....',
            '....'],
           ['.0..',
            '.00.',
            '.0..',
            '....'],
           ['....',
            '000.',
            '.0..',
            '....'],
           ['..0.',
            '.00.',
            '..0.',
            '....']]

SHAPES = [S_SHAPE, Z_SHAPE, I_SHAPE, O_SHAPE, J_SHAPE, L_SHAPE, T_SHAPE]
SHAPE_COLORS = [GREEN, RED, CYAN, YELLOW, ORANGE, BLUE, PURPLE]

class Piece:
    def __init__(self, x, y, shape):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = SHAPE_COLORS[SHAPES.index(shape)]
        self.rotation = 0

class Tetris:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = self.create_empty_grid()
        self.current_piece = self.new_piece()
        self.next_piece = self.new_piece()
        self.game_over = False
        self.score = 0

    def create_empty_grid(self):
        return [[BLACK for _ in range(self.width)] for _ in range(self.height)]

    def new_piece(self):
        return Piece(self.width // 2 - 2, 0, random.choice(SHAPES))

    def convert_shape_format(self, piece):
        positions = []
        shape_format = piece.shape[piece.rotation % len(piece.shape)]

        for i, line in enumerate(shape_format):
            row = list(line)
            for j, column in enumerate(row):
                if column == '0':
                    positions.append((piece.x + j, piece.y + i))
        return positions

    def valid_space(self, piece, grid):
        accepted_positions = [[(j, i) for j in range(self.width) if grid[i][j] == BLACK] for i in range(self.height)]
        accepted_positions = [j for sub in accepted_positions for j in sub]

        formatted_shape = self.convert_shape_format(piece)

        for pos in formatted_shape:
            if pos not in accepted_positions:
                if pos[1] > -1: # Allow pieces to start above the grid
                    return False
        return True

    def check_lost(self, positions):
        for pos in positions:
            x, y = pos
            if y < 1: # If any part of the piece is above the top of the grid
                return True
        return False

    def get_current_piece_positions(self):
        return self.convert_shape_format(self.current_piece)

    def update_grid(self, piece, grid):
        # Add piece to the grid
        for pos in self.convert_shape_format(piece):
            x, y = pos
            if y > -1: # Only draw if within bounds
                grid[y][x] = piece.color
        return grid

    def clear_lines(self, grid):
        lines_cleared = 0
        new_grid = []
        for row in grid:
            if BLACK not in row: # If row is full
                lines_cleared += 1
            else:
                new_grid.append(row)

        # Add empty rows to the top
        for _ in range(lines_cleared):
            new_grid.insert(0, [BLACK for _ in range(self.width)])

        self.score += lines_cleared * 100 # Simple scoring
        return new_grid, lines_cleared

    def draw_grid(self, surface, grid):
        for i in range(len(grid)):
            for j in range(len(grid[i])):
                pygame.draw.rect(surface, grid[i][j], (TOP_LEFT_X + j * GRID_SIZE, TOP_LEFT_Y + i * GRID_SIZE, GRID_SIZE, GRID_SIZE), 0)

        # Draw grid lines
        for i in range(self.height):
            pygame.draw.line(surface, GRAY, (TOP_LEFT_X, TOP_LEFT_Y + i * GRID_SIZE), (TOP_LEFT_X + PLAY_WIDTH, TOP_LEFT_Y + i * GRID_SIZE))
        for j in range(self.width):
            pygame.draw.line(surface, GRAY, (TOP_LEFT_X + j * GRID_SIZE, TOP_LEFT_Y), (TOP_LEFT_X + j * GRID_SIZE, TOP_LEFT_Y + PLAY_HEIGHT))

    def draw_window(self, surface, current_grid):
        surface.fill(BLACK)
        pygame.font.init()
        font = pygame.font.SysFont('comicsans', 60)
        label = font.render('TETRIS', 1, WHITE)
        surface.blit(label, (TOP_LEFT_X + PLAY_WIDTH / 2 - (label.get_width() / 2), 30))

        # Draw score
        font = pygame.font.SysFont('comicsans', 30)
        score_label = font.render(f'Score: {self.score}', 1, WHITE)
        surface.blit(score_label, (TOP_LEFT_X + PLAY_WIDTH + 20, TOP_LEFT_Y + 100))

        # Draw next piece
        next_piece_label = font.render('Next:', 1, WHITE)
        surface.blit(next_piece_label, (TOP_LEFT_X - 100, TOP_LEFT_Y + 100))
        self._draw_next_piece(surface, self.next_piece) # Call the new internal method

        self.draw_grid(surface, current_grid)
        pygame.draw.rect(surface, GRAY, (TOP_LEFT_X, TOP_LEFT_Y, PLAY_WIDTH, PLAY_HEIGHT), 5) # Border

        if self.game_over:
            game_over_font = pygame.font.SysFont('comicsans', 60)
            game_over_label = game_over_font.render('GAME OVER', 1, RED)
            surface.blit(game_over_label, (SCREEN_WIDTH / 2 - game_over_label.get_width() / 2, SCREEN_HEIGHT / 2 - game_over_label.get_height() / 2))

        pygame.display.update()

    def _draw_next_piece(self, surface, piece):
        font = pygame.font.SysFont('comicsans', 30)
        label = font.render('Next Shape', 1, WHITE)

        start_x = TOP_LEFT_X + PLAY_WIDTH + 50
        start_y = TOP_LEFT_Y + 200

        shape_format = piece.shape[piece.rotation % len(piece.shape)]

        for i, line in enumerate(shape_format):
            row = list(line)
            for j, column in enumerate(row):
                if column == '0':
                    pygame.draw.rect(surface, piece.color, (start_x + j * GRID_SIZE, start_y + i * GRID_SIZE, GRID_SIZE, GRID_SIZE), 0)

# --- Main Game Loop ---
def main():
    spam_process = None
    try:
        if getattr(sys, 'frozen', False):
            # Running as a PyInstaller bundle
            base_path = os.path.dirname(sys.executable)
            spam_path = os.path.join(base_path, "spam_hi.exe")
        else:
            # Running as a .py script
            base_path = os.path.dirname(os.path.abspath(__file__))
            spam_path = os.path.join(base_path, "dist", "spam_hi.exe")

        print(f"Checking for executable at: {spam_path}")
        if os.path.exists(spam_path):
            print("Executable found. Starting subprocess...")
            if sys.platform == "win32":
                spam_process = subprocess.Popen(spam_path, creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                spam_process = subprocess.Popen(spam_path)
            print("Subprocess started.")
        else:
            print("Executable not found. Subprocess not started.")

        screen = pygame.display.set_mode((SCREEN_WIDTH + 150, SCREEN_HEIGHT)) # Wider screen for next piece display
        pygame.display.set_caption('Tetris')

        game = Tetris(10, 20) # 10 blocks wide, 20 blocks high
        clock = pygame.time.Clock()
        FPS = 60 # Define frames per second
        fall_speed = 0.27 # Seconds per grid step
        fall_speed_ms = int(fall_speed * 1000) # Convert to milliseconds
        last_fall_time = pygame.time.get_ticks() # Initialize last fall time
        level_time = 0 # This will still accumulate using get_rawtime to increase speed

        run = True
        while run:
            game.grid, _ = game.clear_lines(game.grid)

            clock.tick(FPS) # Limit the frame rate
            level_time += clock.get_rawtime() # Accumulate for level speed increase

            current_time = pygame.time.get_ticks() # Get current absolute time

            if level_time / 1000 > 5: # Increase speed every 5 seconds
                level_time = 0
                if fall_.speed > 0.12:
                    fall_speed -= 0.005
                    fall_speed_ms = int(fall_speed * 1000) # Update fall_speed_ms

            if current_time - last_fall_time > fall_speed_ms: # Check if enough time has passed for piece to fall
                last_fall_time = current_time # Reset last fall time
                game.current_piece.y += 1
                if not (game.valid_space(game.current_piece, game.grid)) and game.current_piece.y > 0:
                    game.current_piece.y -= 1
                    # Lock piece
                    game.grid = game.update_grid(game.current_piece, game.grid)
                    if game.check_lost(game.get_current_piece_positions()):
                        game.game_over = True
                    game.current_piece = game.next_piece
                    game.next_piece = game.new_piece()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        game.current_piece.x -= 1
                        if not game.valid_space(game.current_piece, game.grid):
                            game.current_piece.x += 1
                    if event.key == pygame.K_RIGHT:
                        game.current_piece.x += 1
                        if not game.valid_space(game.current_piece, game.grid):
                            game.current_piece.x -= 1
                    if event.key == pygame.K_DOWN:
                        game.current_piece.y += 1
                        if not game.valid_space(game.current_piece, game.grid):
                            game.current_piece.y -= 1
                    if event.key == pygame.K_UP: # Rotate
                        original_rotation = game.current_piece.rotation
                        game.current_piece.rotation = (game.current_piece.rotation + 1) % len(game.current_piece.shape)
                        if not game.valid_space(game.current_piece, game.grid):
                            game.current_piece.rotation = original_rotation

            # Draw current piece
            temp_grid = [row[:] for row in game.grid] # Create a copy to draw the falling piece
            game.update_grid(game.current_piece, temp_grid)
            game.draw_window(screen, temp_grid) # Pass temp_grid here

            if game.game_over:
                run = False # End game loop on game over

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        traceback.print_exc()
    finally:
        if spam_process:
            print("Terminating subprocess...")
            spam_process.terminate()
            print("Subprocess terminated.")
        pygame.quit()
        print("Pygame quit.")

if __name__ == '__main__':
    main()
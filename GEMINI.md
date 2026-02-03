# Project Overview

This project is a simple Tetris game implemented in Python using the `pygame` library. The game features tetromino movement, rotation, collision detection, line clearing, and a game over condition.

Additionally, the script is configured to execute a file named `hi.exe` if it is present in the same directory.

## Building and Running

### Prerequisites

*   Python 3
*   `pygame` library

### Installation

To install the necessary library, run the following command:

```bash
pip install pygame
```

### Running the Game

To run the game, execute the following command:

```bash
python tetris.py
```

Upon execution, the Tetris game window will appear, and the `hi.exe` file will be launched in the background (if it exists).

## Development Conventions

The code is written in Python and follows standard Python conventions. It uses the `pygame` library for all game-related functionalities, including graphics, event handling, and game loop management. The code is structured with a `Tetris` class that encapsulates the game logic and a `Piece` class to represent the tetrominoes.

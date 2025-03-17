# Stick-Stack-Stone

A strategic game combining tic-tac-toe and rock-paper-scissors.

## Game Overview

Stick-Stack-Stone is a two-player turn-based strategy game that combines the positional gameplay of tic-tac-toe with the throw mechanics of rock-paper-scissors. Players compete to create lines on a 3x3 grid while navigating the unique combat system where each symbol has strengths and weaknesses.

## Rules

### Basic Gameplay

1. The game is played on a 3x3 grid (9 positions).
2. Each move consists of two parts: a symbol (rock, paper, or scissors) and a position (1-9).
3. Players make moves simultaneously each round.
4. The game continues until one player forms a line or the board is filled without a winner (draw).

### Move Resolution

When both players have submitted their moves, the round is resolved as follows:

#### Different Positions
If players choose different empty positions, both symbols are placed on their respective positions.

#### Same Position (Contest)
If both players choose the same empty position, a contest occurs:
- Rock beats Scissors
- Scissors beats Paper
- Paper beats Rock
- The winner's symbol is placed on the contested position
- If both players choose the same symbol, no symbol is placed

#### Placement on Existing Symbol
If a player plays on a position with an existing symbol:
- The move succeeds only if the new symbol beats the existing one
- If the new symbol loses to the existing one, the move fails
- If the new symbol matches the existing one, the move fails

### Winning the Game

A player wins by forming a line (horizontal, vertical, or diagonal) with any combination of symbols. The symbols don't need to match; simply having three positions in a line is enough to win.

## Technical Implementation

### Architecture

Stick-Stack-Stone is implemented in Python with a modular architecture:

- **Game Logic**: Core game rules, move validation, and state management
- **Database Layer**: Session and player move persistence
- **Interface**: Player interaction and game flow control

### Key Components

#### StickStackStone Class

The main game class that implements the `GameInterface`. It handles:

- Game state management
- Move validation and processing
- Round resolution
- Win detection

#### GameDatabase Class

Provides persistent storage for game sessions and player moves using a JSON file:

- Session creation and joining
- Player move tracking
- Game state persistence
- Concurrent access handling using locks

### Round Processing

The game uses a unique round-based approach to handle simultaneous moves:

1. Each player submits a move independently
2. Moves are stored in the current round with the player ID as the key
3. When all players have submitted their moves, the round is processed
4. The board is updated based on the resolution rules
5. A new round is initialized with null entries for all players

### Session Management

Multiple game sessions can run concurrently:

- Each session has a unique ID
- Players can create or join sessions
- Player identities are mapped to numeric IDs (1 or 2) within a session
- Game state is stored per session

## Directory Structure

```
stick_stack_stone/
├── src/
│   ├── stick_stack_stone.py   # Main game implementation
│   ├── database.py            # Database implementation
│   └── stick_stack_stone_db.json # Game session database
└── README.md                  # This documentation
```

## How to Play

1. Start the game
2. Choose to create a new game (N) or join an existing one (J + session ID)
3. Make your move by selecting a throw (0 for rock, 1 for paper, 2 for scissors) and a position (1-9)
4. Wait for the other player to move
5. The game will process the round and update the board
6. Repeat until a player wins or the game ends in a draw

## Bot Play

The game includes a bot implementation with three difficulty levels:

- **Easy**: Makes random moves
- **Medium**: Looks for winning moves and tries to counter existing pieces
- **Hard**: Uses more sophisticated win detection and blocking strategies

## Future Enhancements

- Graphical user interface
- Online multiplayer support
- Tournament mode
- Statistics tracking
- Different board sizes and game variations

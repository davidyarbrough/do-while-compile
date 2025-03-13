# doWhileCompile Games Packaging

This directory contains games that can be played on the doWhileCompile platform. Each game is packaged as an independent Python library that can be imported and used by the server.

## Game Structure

Each game should be organized as follows:

```
games/
└── your_game_name/
    ├── __init__.py        # Exports your game class
    ├── setup.py           # Package configuration for installation
    ├── src/
    │   ├── __init__.py    # Package marker
    │   └── your_game.py   # Main game implementation
    └── tests/
        ├── __init__.py    # Package marker
        └── test_your_game.py  # Tests for your game
```

## Creating a New Game

To create a new game:

1. Create a new directory under `games/` with your game's name
2. Implement the required files following the structure above
3. Ensure your game class inherits from `GameInterface` in `games/game_interface.py`
4. Export your game class in your package's `__init__.py`

## Game Interface

All games must implement the `GameInterface` abstract base class. This interface defines the methods that the server will use to interact with your game.

```python
from games.game_interface import GameInterface

class YourGame(GameInterface):
    @property
    def name(self) -> str:
        # Return your game's unique identifier
        return "your-game-name"
    
    # Implement all other required methods from GameInterface
```

## Building Your Game

To build your game as a distributable package:

```bash
cd games/your_game_name
python -m build
```

This will create a distributable package in the `dist/` directory.

## Installing a Game

To install your game into the platform:

```bash
pip install -e games/your_game_name
```

This installs your game in development mode, allowing you to make changes without reinstalling.

## Game Discovery

The server automatically discovers and loads all games in the `games/` directory by importing them and looking for classes that implement the `GameInterface`. Make sure your game is properly exported in your package's `__init__.py` file.

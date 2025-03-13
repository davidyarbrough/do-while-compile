"""
doWhileCompile Games Package

This package contains all games that can be run on the doWhileCompile platform.
Each game is packaged as an independent module that can be imported by the server.
"""

import os
import importlib
import pkgutil
from typing import Dict, Type, List
from games.game_interface import GameInterface

# Dictionary to store all available games
available_games: Dict[str, Type[GameInterface]] = {}

def discover_games() -> List[Type[GameInterface]]:
    """
    Discover and load all available game implementations.
    
    Returns:
        List[Type[GameInterface]]: A list of all available game classes.
    """
    games = []
    
    # Get the current package path
    package_path = os.path.dirname(os.path.abspath(__file__))
    
    # Iterate over all subdirectories in the games package
    for _, name, ispkg in pkgutil.iter_modules([package_path]):
        # Skip the current package and non-packages
        if name != "__pycache__" and ispkg:
            try:
                # Try to import the game module
                game_module = importlib.import_module(f"games.{name}")
                
                # Find all GameInterface subclasses in the module
                for attr_name in dir(game_module):
                    attr = getattr(game_module, attr_name)
                    
                    # Check if it's a class and a subclass of GameInterface
                    if (isinstance(attr, type) and 
                        issubclass(attr, GameInterface) and 
                        attr != GameInterface):
                        games.append(attr)
                        
                        # Store the game in the available_games dictionary
                        game_instance = attr()
                        available_games[game_instance.name] = attr
            except (ImportError, AttributeError) as e:
                print(f"Failed to load game package {name}: {e}")
    
    return games

# Initialize the available_games dictionary
discover_games()

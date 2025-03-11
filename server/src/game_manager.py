#!/usr/bin/env python3
"""
GameManager for doWhileCompile server

This module handles game discovery and management for the server.
"""

import os
import sys
import importlib.util
import inspect
from typing import List, Dict, Any, Optional

# Add the project root to the Python path to allow importing from games directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, project_root)

# Import the game interface
from games.game_interface import GameInterface


class GameManager:
    """
    Manages game discovery and instantiation for the server.
    
    This class scans a directory for game modules, loads them, and provides
    access to available games and their information.
    """
    
    def __init__(self, games_dir=None):
        """
        Initialize the GameManager with a directory to scan for games.
        
        Args:
            games_dir (str, optional): Path to the directory containing game files.
                If None, uses the default games directory in the project.
        """
        self.games_dir = games_dir or os.path.join(project_root, 'games')
        self.games = {}
        self.game_classes = {}
    
    def discover_games(self) -> None:
        """
        Scan the games directory for game modules and load them.
        
        This method looks for Python files in the games directory and loads any
        classes that implement the GameInterface.
        """
        # Clear existing games
        self.games = {}
        self.game_classes = {}
        
        # Scan the games directory
        if not os.path.exists(self.games_dir):
            print(f"Games directory '{self.games_dir}' does not exist.")
            return
        
        # Get Python files in the games directory, excluding __init__.py and test files
        game_files = [f for f in os.listdir(self.games_dir) 
                     if f.endswith('.py') 
                     and not f.startswith('__') 
                     and not f.startswith('test_')]
        
        loaded_count = 0
        
        # Load each game file
        for game_file in game_files:
            try:
                # Get the module name (filename without .py)
                module_name = os.path.splitext(game_file)[0]
                
                # Load the module
                module_path = os.path.join(self.games_dir, game_file)
                spec = importlib.util.spec_from_file_location(module_name, module_path)
                if spec is None:
                    print(f"Could not create spec for '{module_path}'")
                    continue
                    
                module = importlib.util.module_from_spec(spec)
                try:
                    spec.loader.exec_module(module)
                except ImportError as e:
                    print(f"Import error loading '{module_path}': {e}")
                    continue
                except Exception as e:
                    print(f"Error executing module '{module_path}': {e}")
                    continue
                
                # Find all classes in the module that implement GameInterface
                found_game_class = False
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    try:
                        if (hasattr(obj, '__mro__') and 
                            GameInterface in obj.__mro__ and 
                            obj is not GameInterface and 
                            hasattr(obj, 'name') and 
                            hasattr(obj, 'description') and 
                            hasattr(obj, 'tags')):
                            
                            # Create an instance of the game
                            instance = obj()
                            
                            # Store the game info and class
                            game_name = instance.name
                            self.games[game_name] = {
                                'name': game_name,
                                'description': instance.description,
                                'tags': instance.tags,
                                'file': game_file,
                                'class': name
                            }
                            self.game_classes[game_name] = obj
                            found_game_class = True
                            loaded_count += 1
                            print(f"Loaded game: {game_name}")
                    except Exception as e:
                        print(f"Error checking class '{name}' in '{game_file}': {e}")
                        continue
                        
                if not found_game_class:
                    print(f"No valid game classes found in '{game_file}'")
            
            except Exception as e:
                print(f"Error loading game file '{game_file}': {e}")
                continue
        
        print(f"Discovered {loaded_count} games.")
    
    def get_available_games(self) -> List[Dict[str, Any]]:
        """
        Get a list of available games with their information.
        
        Returns:
            List[Dict[str, Any]]: A list of dictionaries containing game information.
        """
        return [self.games[game_name] for game_name in self.games]
    
    def get_game_instance(self, game_name: str) -> Optional[GameInterface]:
        """
        Get an instance of a specific game.
        
        Args:
            game_name (str): The name of the game to instantiate.
            
        Returns:
            Optional[GameInterface]: An instance of the requested game,
                or None if the game is not available.
        """
        if game_name not in self.game_classes:
            return None
        
        # Create and return a new instance of the game
        return self.game_classes[game_name]()

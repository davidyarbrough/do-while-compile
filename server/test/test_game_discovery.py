#!/usr/bin/env python3
"""
Test file for the server's game discovery functionality.
Following the Test-Driven Development Constitution, tests must be written before implementation.
"""

import unittest
import os
import sys
import tempfile
import shutil
import importlib.util
import inspect
from unittest.mock import patch, MagicMock

# Add project paths to the path to allow imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
sys.path.insert(0, project_root)

# Import modules that don't exist yet (will fail at first, as expected by TDD)
try:
    from game_manager import GameManager
except ImportError:
    # For first run, define a placeholder to allow the test to compile
    class GameManager:
        """Placeholder for the actual GameManager implementation"""
        def __init__(self, games_dir=None):
            pass
        
        def discover_games(self):
            pass
        
        def get_available_games(self):
            return []


class TestGameDiscovery(unittest.TestCase):
    """Test cases for the server's game discovery functionality"""
    
    def setUp(self):
        """Setup test environment before each test"""
        # Create a temporary directory for test games
        self.test_games_dir = tempfile.mkdtemp()
        
        # Create test games directory structure if needed
        os.makedirs(os.path.join(project_root, 'games'), exist_ok=True)
        
        # Create a test game file
        with open(os.path.join(self.test_games_dir, 'test_game.py'), 'w') as f:
            f.write("""
import os
import sys

# Add the project root to the Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, project_root)

from games.game_interface import GameInterface

class TestGame(GameInterface):
    @property
    def name(self):
        return "test-game"
    
    @property
    def description(self):
        return "A test game"
    
    @property
    def tags(self):
        return ["test", "simple"]
    
    def start(self):
        return {"status": "started"}
    
    def process_move(self, move):
        return {"status": "updated"}
    
    def get_state(self):
        return {"status": "current"}
""")
        
        # Create an __init__.py file in the test games directory
        with open(os.path.join(self.test_games_dir, '__init__.py'), 'w') as f:
            f.write("""# Test games package\n""")
        
        # Initialize the game manager with the test directory
        self.game_manager = GameManager(games_dir=self.test_games_dir)
        
        # Force discovery to use the test directory
        self.game_manager.games_dir = self.test_games_dir
    
    def tearDown(self):
        """Clean up after each test"""
        # Remove the temporary directory
        shutil.rmtree(self.test_games_dir)
    
    def test_discover_games(self):
        """Test that the server can discover games in the games directory"""
        # Run the discovery process
        self.game_manager.discover_games()
        
        # Get the list of available games
        available_games = self.game_manager.get_available_games()
        
        # Check that at least one game was discovered
        self.assertTrue(len(available_games) > 0)
        
        # Check that the test game is in the list
        test_game_found = False
        for game_info in available_games:
            if game_info['name'] == 'test-game':
                test_game_found = True
                break
        
        self.assertTrue(test_game_found)
    
    def test_game_info(self):
        """Test that the server correctly retrieves game information"""
        # Run the discovery process
        self.game_manager.discover_games()
        
        # Get the list of available games
        available_games = self.game_manager.get_available_games()
        
        # Find the test game
        test_game_info = None
        for game_info in available_games:
            if game_info['name'] == 'test-game':
                test_game_info = game_info
                break
        
        # Check that the test game was found
        self.assertIsNotNone(test_game_info)
        
        # Check that the game info is correct
        self.assertEqual(test_game_info['name'], 'test-game')
        self.assertEqual(test_game_info['description'], 'A test game')
        self.assertIn('test', test_game_info['tags'])
        self.assertIn('simple', test_game_info['tags'])


if __name__ == '__main__':
    unittest.main()

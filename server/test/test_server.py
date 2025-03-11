#!/usr/bin/env python3
"""
Test file for the server's connection handling and client interaction.
Following the Test-Driven Development Constitution, tests must be written before implementation.
"""

import unittest
import os
import sys
import socket
import threading
import time
import json
from unittest.mock import patch, MagicMock

# Add the src directory to the path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

# Import modules that don't exist yet (will fail at first, as expected by TDD)
try:
    from server import GameServer
    from game_manager import GameManager
except ImportError:
    # For first run, define placeholders to allow the test to compile
    class GameServer:
        """Placeholder for the actual GameServer implementation"""
        def __init__(self, host='localhost', port=7654, games_dir=None):
            self.host = host
            self.port = port
            self.game_manager = None
            self.running = False
            
        def start(self):
            self.running = True
            
        def stop(self):
            self.running = False
            
    class GameManager:
        """Placeholder for the actual GameManager implementation"""
        def __init__(self, games_dir=None):
            pass
        
        def discover_games(self):
            pass
        
        def get_available_games(self):
            return []
        
        def get_game_instance(self, game_name):
            return None


class MockGame:
    """Mock game implementation for testing"""
    
    def __init__(self, name="mock-game", description="A mock game", tags=None):
        self.name_val = name
        self.desc_val = description
        self.tags_val = tags or ["mock", "test"]
        self._state = {"status": "not_started"}
        
    @property
    def name(self):
        return self.name_val
    
    @property
    def description(self):
        return self.desc_val
    
    @property
    def tags(self):
        return self.tags_val
    
    def start(self):
        self._state = {"status": "started", "message": "Game started"}
        return self._state
    
    def process_move(self, move):
        self._state = {"status": "updated", "message": f"Processed move: {move}"}
        return self._state
    
    def get_state(self):
        return self._state


class TestServer(unittest.TestCase):
    """Test cases for the server's connection handling and client interaction"""
    
    @patch('game_manager.GameManager')
    def setUp(self, mock_game_manager_class):
        """Setup test environment before each test"""
        # Create a mock game manager
        self.mock_game_manager = mock_game_manager_class.return_value
        
        # Configure the mock game manager
        mock_game_info = [
            {"name": "mock-game", "description": "A mock game", "tags": ["mock", "test"]}
        ]
        self.mock_game_manager.get_available_games.return_value = mock_game_info
        
        # Create a mock game instance
        self.mock_game = MockGame()
        self.mock_game_manager.get_game_instance.return_value = self.mock_game
        
        # Create a test server
        self.test_server = GameServer(host='localhost', port=0)  # Use port 0 to get a random available port
        self.test_server.game_manager = self.mock_game_manager
        
        # Start the server in a separate thread
        self.server_thread = threading.Thread(target=self.test_server.start)
        self.server_thread.daemon = True
        self.server_thread.start()
        
        # Wait for the server to start
        time.sleep(0.1)
        
        # Ensure the server is running and get the assigned port
        self.assertTrue(self.test_server.running)
        self.server_port = self.test_server.port
    
    def tearDown(self):
        """Clean up after each test"""
        # Stop the server
        self.test_server.stop()
        
        # Wait for the server thread to finish
        self.server_thread.join(timeout=1.0)
        
        # Ensure the server is stopped
        self.assertFalse(self.test_server.running)
    
    def test_list_games(self):
        """Test that the server can provide a list of available games"""
        # Create a client socket
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(('localhost', self.server_port))
        
        try:
            # Send a request for the list of games
            request = json.dumps({"command": "list_games"})
            client.send(request.encode('utf-8'))
            
            # Receive the response
            response = client.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            # Check that the response contains the list of games
            self.assertIn('games', response_data)
            self.assertEqual(len(response_data['games']), 1)
            self.assertEqual(response_data['games'][0]['name'], 'mock-game')
            self.assertEqual(response_data['games'][0]['description'], 'A mock game')
            self.assertIn('mock', response_data['games'][0]['tags'])
            self.assertIn('test', response_data['games'][0]['tags'])
        finally:
            client.close()
    
    def test_start_game(self):
        """Test that the server can start a game for a client"""
        # Create a client socket
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(('localhost', self.server_port))
        
        try:
            # Send a request to start a game
            request = json.dumps({"command": "start_game", "game_name": "mock-game"})
            client.send(request.encode('utf-8'))
            
            # Receive the response
            response = client.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            # Check that the response indicates the game has started
            self.assertIn('status', response_data)
            self.assertEqual(response_data['status'], 'started')
            self.assertIn('message', response_data)
            self.assertEqual(response_data['message'], 'Game started')
        finally:
            client.close()
    
    def test_process_move(self):
        """Test that the server can process a move for a client"""
        # Create a client socket
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(('localhost', self.server_port))
        
        try:
            # Send a request to start a game
            request = json.dumps({"command": "start_game", "game_name": "mock-game"})
            client.send(request.encode('utf-8'))
            
            # Receive the response
            response = client.recv(4096).decode('utf-8')
            
            # Send a move
            request = json.dumps({"command": "make_move", "move": "test_move"})
            client.send(request.encode('utf-8'))
            
            # Receive the response
            response = client.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            # Check that the response indicates the move was processed
            self.assertIn('status', response_data)
            self.assertEqual(response_data['status'], 'updated')
            self.assertIn('message', response_data)
            self.assertEqual(response_data['message'], 'Processed move: test_move')
        finally:
            client.close()


if __name__ == '__main__':
    unittest.main()

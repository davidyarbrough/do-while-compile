#!/usr/bin/env python3
"""
Test file for the doWhileCompile client implementation.
Following the Test-Driven Development Constitution, we're creating tests before implementation.
"""

import unittest
import os
import sys
import socket
import json
import threading
import time
from unittest.mock import patch, MagicMock, Mock

# Add project paths to the path to allow imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
sys.path.insert(0, project_root)

# Import the client modules (will fail initially as expected in TDD)
try:
    from client.src.client import GameClient
except ImportError:
    # This is expected when following TDD principles
    # Create placeholder classes that will fail tests
    class GameClient:
        def __init__(self, *args, **kwargs):
            pass
        
        def connect(self, *args, **kwargs):
            return False
        
        def list_games(self, *args, **kwargs):
            return []
        
        def start_game(self, *args, **kwargs):
            return {}
        
        def make_move(self, *args, **kwargs):
            return {}
        
        def get_state(self, *args, **kwargs):
            return {}
        
        def download_game(self, *args, **kwargs):
            return {}
        
        def disconnect(self, *args, **kwargs):
            pass


class TestGameClient(unittest.TestCase):
    """Tests for the GameClient class"""
    
    def setUp(self):
        """Setup for each test"""
        # Create a mock socket and response
        self.mock_socket = Mock()
        self.mock_socket.connect = Mock()
        self.mock_socket.send = Mock()
        self.mock_socket.recv = Mock()
        self.mock_socket.close = Mock()
        
        # Patch socket.socket to return our mock
        self.socket_patcher = patch('socket.socket', return_value=self.mock_socket)
        self.mock_socket_class = self.socket_patcher.start()
        
        # Create a client with the patched socket
        self.client = GameClient('localhost', 7654)
        # Set socket explicitly to avoid connection issues
        self.client.socket = self.mock_socket
    
    def test_connect(self):
        """Test connecting to the server"""
        # Reset the client socket to None to test connect
        self.client.socket = None
        
        # Configure mock
        self.mock_socket.connect.return_value = None
        
        # Test
        result = self.client.connect()
        
        # Verify
        self.assertTrue(result)
        self.mock_socket.connect.assert_called_once_with(('localhost', 7654))
    
    def test_connect_failure(self):
        """Test handling connection failures"""
        # Reset the client socket to None to test connect
        self.client.socket = None
        
        # Configure mock to raise an exception
        self.mock_socket.connect.side_effect = socket.error("Connection refused")
        
        # Test
        result = self.client.connect()
        
        # Verify
        self.assertFalse(result)
    
    def test_list_games(self):
        """Test listing available games"""
        # Configure mock
        mock_response = {
            "status": "success",
            "games": [
                {
                    "name": "test-game",
                    "description": "A test game",
                    "tags": ["test", "simple"]
                }
            ]
        }
        self.mock_socket.recv.return_value = json.dumps(mock_response).encode('utf-8')
        
        # Reset send mock to ensure clean test
        self.mock_socket.send.reset_mock()
        
        # Test
        games = self.client.list_games()
        
        # Verify
        self.assertEqual(len(games), 1)
        self.assertEqual(games[0]["name"], "test-game")
        self.mock_socket.send.assert_called_once()
        request = json.loads(self.mock_socket.send.call_args[0][0].decode('utf-8'))
        self.assertEqual(request["command"], "list_games")
    
    def test_start_game(self):
        """Test starting a game"""
        # Configure mock
        mock_response = {
            "status": "started",
            "message": "Game started successfully",
            "options": {
                "A": "Option A",
                "B": "Option B"
            }
        }
        self.mock_socket.recv.return_value = json.dumps(mock_response).encode('utf-8')
        
        # Reset send mock to ensure clean test
        self.mock_socket.send.reset_mock()
        
        # Test
        result = self.client.start_game("test-game")
        
        # Verify
        self.assertEqual(result["status"], "started")
        self.assertEqual(result["message"], "Game started successfully")
        self.mock_socket.send.assert_called_once()
        request = json.loads(self.mock_socket.send.call_args[0][0].decode('utf-8'))
        self.assertEqual(request["command"], "start_game")
        self.assertEqual(request["game_name"], "test-game")
    
    def test_make_move(self):
        """Test making a move in a game"""
        # Configure mock
        mock_response = {
            "status": "updated",
            "message": "Move processed",
            "options": {
                "C": "Option C",
                "D": "Option D"
            }
        }
        self.mock_socket.recv.return_value = json.dumps(mock_response).encode('utf-8')
        
        # Reset send mock to ensure clean test
        self.mock_socket.send.reset_mock()
        
        # Test
        result = self.client.make_move("A")
        
        # Verify
        self.assertEqual(result["status"], "updated")
        self.assertEqual(result["message"], "Move processed")
        self.mock_socket.send.assert_called_once()
        request = json.loads(self.mock_socket.send.call_args[0][0].decode('utf-8'))
        self.assertEqual(request["command"], "make_move")
        self.assertEqual(request["move"], "A")
    
    def test_get_state(self):
        """Test getting the current game state"""
        # Configure mock
        mock_response = {
            "status": "waiting",
            "message": "Waiting for player move",
            "options": {
                "X": "Option X",
                "Y": "Option Y"
            }
        }
        self.mock_socket.recv.return_value = json.dumps(mock_response).encode('utf-8')
        
        # Reset send mock to ensure clean test
        self.mock_socket.send.reset_mock()
        
        # Test
        result = self.client.get_state()
        
        # Verify
        self.assertEqual(result["status"], "waiting")
        self.assertEqual(result["message"], "Waiting for player move")
        self.mock_socket.send.assert_called_once()
        request = json.loads(self.mock_socket.send.call_args[0][0].decode('utf-8'))
        self.assertEqual(request["command"], "get_state")
    
    def test_download_game(self):
        """Test downloading a game"""
        # Configure mock
        mock_response = {
            "status": "success",
            "game_name": "test-game",
            "file_name": "test_game.py",
            "content": "# Game content"
        }
        self.mock_socket.recv.return_value = json.dumps(mock_response).encode('utf-8')
        
        # Reset send mock to ensure clean test
        self.mock_socket.send.reset_mock()
        
        # Test
        result = self.client.download_game("test-game")
        
        # Verify
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["game_name"], "test-game")
        self.assertEqual(result["content"], "# Game content")
        self.mock_socket.send.assert_called_once()
        request = json.loads(self.mock_socket.send.call_args[0][0].decode('utf-8'))
        self.assertEqual(request["command"], "download_game")
        self.assertEqual(request["game_name"], "test-game")
    
    def test_disconnect(self):
        """Test disconnecting from the server"""
        # Reset close mock to ensure clean test
        self.mock_socket.close.reset_mock()
        
        # Test
        self.client.disconnect()
        
        # Verify
        self.mock_socket.close.assert_called_once()
    
    def test_handle_error_response(self):
        """Test handling error responses from the server"""
        # Configure mock
        mock_response = {
            "status": "error",
            "message": "Invalid game name"
        }
        self.mock_socket.recv.return_value = json.dumps(mock_response).encode('utf-8')
        
        # Reset send mock to ensure clean test
        self.mock_socket.send.reset_mock()
        
        # Test
        result = self.client.start_game("nonexistent-game")
        
        # Verify
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["message"], "Invalid game name")


    def tearDown(self):
        """Clean up after each test"""
        # Stop the patcher
        self.socket_patcher.stop()


if __name__ == '__main__':
    unittest.main()

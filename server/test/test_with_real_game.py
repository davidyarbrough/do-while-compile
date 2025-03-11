#!/usr/bin/env python3
"""
Test file for the server using the real 'the-game' implementation.
This test verifies that the server can discover and serve an actual game.
"""

import unittest
import os
import sys
import socket
import threading
import time
import json
from unittest.mock import patch

# Add project paths to the path to allow imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
sys.path.insert(0, project_root)

# Import the server components
from server.src.server import GameServer
from server.src.game_manager import GameManager


class TestServerWithRealGame(unittest.TestCase):
    """Test the server with the real 'the-game' implementation"""
    
    def setUp(self):
        """Setup the test environment"""
        # Create a game manager that will scan the actual games directory
        self.game_manager = GameManager()
        
        # Create a server with a random available port
        self.server = GameServer(host='localhost', port=0, games_dir=os.path.join(project_root, 'games'))
        self.server.game_manager = self.game_manager
        
        # Start the server in a separate thread
        self.server_thread = threading.Thread(target=self.server.start)
        self.server_thread.daemon = True
        self.server_thread.start()
        
        # Wait for the server to start
        time.sleep(0.1)
        
        # Get the assigned port
        self.port = self.server.port
    
    def tearDown(self):
        """Clean up after the test"""
        # Stop the server
        self.server.stop()
        
        # Wait for the server thread to finish
        self.server_thread.join(timeout=1.0)
    
    def test_discover_and_play_the_game(self):
        """Test that the server can discover and serve 'the-game'"""
        # Create a client socket
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(('localhost', self.port))
        
        try:
            # Request the list of games
            request = json.dumps({"command": "list_games"})
            client.send(request.encode('utf-8'))
            
            # Receive the response
            response = client.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            # Check that the response contains games
            self.assertIn('games', response_data)
            self.assertTrue(len(response_data['games']) > 0)
            
            # Find 'the-game' in the list
            the_game = None
            for game in response_data['games']:
                if game['name'] == 'the-game':
                    the_game = game
                    break
            
            # Check that 'the-game' was found
            self.assertIsNotNone(the_game)
            self.assertEqual(the_game['name'], 'the-game')
            self.assertTrue('description' in the_game)
            self.assertTrue('tags' in the_game)
            
            # Start 'the-game'
            request = json.dumps({"command": "start_game", "game_name": "the-game"})
            client.send(request.encode('utf-8'))
            
            # Receive the response
            response = client.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            # Check that the player loses immediately (as per the game's rules)
            self.assertEqual(response_data['status'], 'lost')
            self.assertIn('message', response_data)
            self.assertIn('options', response_data)
            self.assertIn('Q', response_data['options'])
            self.assertIn('R', response_data['options'])
            
            # Test the replay option
            request = json.dumps({"command": "make_move", "move": "R"})
            client.send(request.encode('utf-8'))
            
            # Receive the response
            response = client.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            # Check that the player loses again
            self.assertEqual(response_data['status'], 'lost')
            
            # Test the quit option
            request = json.dumps({"command": "make_move", "move": "Q"})
            client.send(request.encode('utf-8'))
            
            # Receive the response
            response = client.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            # Check that the player quit
            self.assertEqual(response_data['status'], 'quit')
            
        finally:
            client.close()


if __name__ == '__main__':
    unittest.main()

#!/usr/bin/env python3
"""
Test file for the doWhileCompile command-line interface.
Following the Test-Driven Development Constitution, we're creating tests before implementation.
"""

import unittest
import os
import sys
import io
from unittest.mock import patch, MagicMock, Mock

# Add project paths to the path to allow imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
sys.path.insert(0, project_root)

# Import the CLI module
from client.src.cli import CLI, main


class TestCLI(unittest.TestCase):
    """Tests for the CLI class"""
    
    def setUp(self):
        """Setup for each test"""
        # Create a mock GameClient
        self.mock_client = Mock()
        
        # Configure default responses
        self.mock_client.connect.return_value = True
        self.mock_client.list_games.return_value = [
            {
                "name": "test-game",
                "description": "A test game",
                "tags": ["test", "simple"]
            }
        ]
        self.mock_client.start_game.return_value = {
            "status": "started",
            "message": "Game started",
            "options": {
                "A": "Option A",
                "B": "Option B"
            }
        }
        
        # Create a CLI with the mock client
        self.cli = CLI(client=self.mock_client)
    
    def test_initialization(self):
        """Test CLI initialization"""
        # Create a CLI with default parameters
        cli = CLI()
        
        # Verify defaults
        self.assertIsNotNone(cli)
        
        # Create with custom parameters
        cli = CLI(host='example.com', port=1234)
        self.assertEqual(cli.host, 'example.com')
        self.assertEqual(cli.port, 1234)
    
    def test_connect(self):
        """Test connecting to the server"""
        # Configure mock
        self.mock_client.connect.return_value = True
        
        # Test with predefined mock client
        with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
            result = self.cli.connect()
            
            # Verify
            self.assertTrue(result)
            self.assertIn("Connected to server", fake_stdout.getvalue())
    
    def test_connect_failure(self):
        """Test handling connection failures"""
        # Configure mock
        self.mock_client.connect.return_value = False
        
        # Test
        with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
            result = self.cli.connect()
            
            # Verify
            self.assertFalse(result)
            self.assertIn("Failed to connect", fake_stdout.getvalue())
    
    def test_list_games(self):
        """Test listing available games"""
        # Test
        with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
            self.cli.list_games()
            
            # Verify
            output = fake_stdout.getvalue()
            self.assertIn("Available Games:", output)
            self.assertIn("test-game", output)
            self.assertIn("A test game", output)
            self.mock_client.list_games.assert_called_once()
    
    def test_play_game(self):
        """Test playing a game through the CLI"""
        # Configure mock for input sequence
        input_sequence = ['test-game', 'A', 'quit']
        
        # Configure mock for make_move response
        self.mock_client.make_move.return_value = {
            "status": "updated",
            "message": "Move processed",
            "options": {
                "C": "Option C",
                "D": "Option D"
            }
        }
        
        # Test the play_game method
        with patch('builtins.input', side_effect=input_sequence):
            with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
                self.cli.play_game()
                
                # Verify
                output = fake_stdout.getvalue()
                self.assertIn("Starting game: test-game", output)
                self.assertIn("Game started", output)
                self.assertIn("Move processed", output)
                self.mock_client.start_game.assert_called_once_with("test-game")
                self.mock_client.make_move.assert_called_once_with("A")
    
    def test_display_help(self):
        """Test displaying the help menu"""
        with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
            self.cli.display_help()
            
            # Verify
            output = fake_stdout.getvalue()
            self.assertIn("doWhileCompile Client Help", output)
            self.assertIn("Commands:", output)
    
    def test_run_list_command(self):
        """Test running the CLI with the 'list' command"""
        # Configure mock for input sequence
        input_sequence = ['list', 'quit']
        
        # Test the run method
        with patch('builtins.input', side_effect=input_sequence):
            with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
                self.cli.run()
                
                # Verify
                output = fake_stdout.getvalue()
                self.assertIn("Available Games:", output)
                self.mock_client.list_games.assert_called_once()
    
    def test_run_play_command(self):
        """Test running the CLI with the 'play' command"""
        # Configure mock for input sequence
        input_sequence = ['play', 'test-game', 'A', 'quit', 'quit']
        
        # Configure mock for make_move response
        self.mock_client.make_move.return_value = {
            "status": "updated",
            "message": "Move processed",
            "options": {
                "C": "Option C",
                "D": "Option D"
            }
        }
        
        # Test the run method
        with patch('builtins.input', side_effect=input_sequence):
            with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
                self.cli.run()
                
                # Verify
                output = fake_stdout.getvalue()
                self.assertIn("Starting game: test-game", output)
                self.mock_client.start_game.assert_called_once_with("test-game")
    
    def test_run_help_command(self):
        """Test running the CLI with the 'help' command"""
        # Configure mock for input sequence
        input_sequence = ['help', 'quit']
        
        # Test the run method
        with patch('builtins.input', side_effect=input_sequence):
            with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
                self.cli.run()
                
                # Verify
                output = fake_stdout.getvalue()
                self.assertIn("doWhileCompile Client Help", output)
    
    def test_run_invalid_command(self):
        """Test running the CLI with an invalid command"""
        # Configure mock for input sequence
        input_sequence = ['invalid', 'quit']
        
        # Test the run method
        with patch('builtins.input', side_effect=input_sequence):
            with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
                self.cli.run()
                
                # Verify
                output = fake_stdout.getvalue()
                self.assertIn("Unknown command", output)
    
    def test_main_function(self):
        """Test the main function that runs the CLI"""
        # Patch the CLI class and argparse
        with patch('client.src.cli.CLI') as mock_cli_class:
            # Configure the mock CLI instance
            mock_cli = Mock()
            mock_cli_class.return_value = mock_cli
            
            # Patch sys.argv for command line arguments
            with patch('sys.argv', ['cli.py', '--host', 'localhost', '--port', '7654']):
                # Patch sys.exit to prevent actual exit
                with patch('sys.exit'):
                    # Call the main function
                    main()
                    
                    # Verify
                    mock_cli_class.assert_called_once_with(host='localhost', port=7654)
                    mock_cli.run.assert_called_once()


if __name__ == '__main__':
    unittest.main()

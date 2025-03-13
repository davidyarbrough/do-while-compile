#!/usr/bin/env python3
"""
Test file for "the-game" implementation.
Following the Test-Driven Development Constitution, tests must be written before implementation.
"""

import unittest
from unittest.mock import patch, MagicMock
import io
import sys

# Import the game
from games.the_game import TheGame


class TestTheGame(unittest.TestCase):
    """Test cases for 'the-game'"""

    def setUp(self):
        """Setup test environment before each test"""
        self.game = TheGame()
        
    def test_game_attributes(self):
        """Test that the game has the required attributes"""
        self.assertTrue(hasattr(self.game, 'name'))
        self.assertEqual(self.game.name, "the-game")
        self.assertTrue(hasattr(self.game, 'description'))
        self.assertTrue(hasattr(self.game, 'tags'))
        self.assertIsInstance(self.game.tags, list)
        
    def test_player_automatically_loses(self):
        """Test that a player automatically loses when they play"""
        game_state = self.game.start()
        self.assertEqual(game_state['status'], 'lost')
        self.assertIn('message', game_state)
        self.assertIn('you lose', game_state['message'].lower())
        
    def test_player_options(self):
        """Test that a player has the options to Quit or Replay"""
        game_state = self.game.start()
        self.assertIn('options', game_state)
        options = game_state['options']
        self.assertIn('Q', options)
        self.assertIn('R', options)
        self.assertEqual(options['Q'], 'Quit')
        self.assertEqual(options['R'], 'Replay')
        
    def test_player_replay(self):
        """Test that a player loses again when they replay"""
        game_state = self.game.start()
        # Simulate replay
        replay_state = self.game.process_move('R')
        self.assertEqual(replay_state['status'], 'lost')
        self.assertIn('message', replay_state)
        self.assertIn('you lose', replay_state['message'].lower())
        
    def test_player_quit(self):
        """Test that a player can quit the game"""
        game_state = self.game.start()
        # Simulate quit
        quit_state = self.game.process_move('Q')
        self.assertEqual(quit_state['status'], 'quit')
        
    def test_invalid_move(self):
        """Test handling of invalid moves"""
        game_state = self.game.start()
        # Simulate invalid move
        invalid_state = self.game.process_move('X')
        self.assertEqual(invalid_state['status'], 'error')
        self.assertIn('message', invalid_state)
        self.assertIn('invalid', invalid_state['message'].lower())
        
    def test_game_interface(self):
        """Test that the game implements the required game interface methods"""
        self.assertTrue(hasattr(self.game, 'start'))
        self.assertTrue(callable(getattr(self.game, 'start')))
        self.assertTrue(hasattr(self.game, 'process_move'))
        self.assertTrue(callable(getattr(self.game, 'process_move')))
        self.assertTrue(hasattr(self.game, 'get_state'))
        self.assertTrue(callable(getattr(self.game, 'get_state')))


if __name__ == '__main__':
    unittest.main()

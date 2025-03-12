#!/usr/bin/env python3
"""
Test file for the Stick-Stack-Stone game, which combines tic-tac-toe and rock-paper-scissors.
"""

import unittest
import sys
import os
import json
from unittest.mock import Mock, patch

# Add the parent directory to the path to import the game
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

# Import the game (this will fail initially as we develop in TDD style)
try:
    from games.stick_stack_stone import StickStackStone
except ImportError:
    # This is expected when following TDD principles
    class StickStackStone:
        """Mock class for the game that will fail tests."""
        
        def __init__(self):
            pass
            
        def get_info(self):
            return {}
            
        def start_game(self):
            return {}
            
        def make_move(self, move, player_id):
            return {}
            
        def get_state(self, player_id=None):
            return {}


class TestStickStackStone(unittest.TestCase):
    """Test cases for the Stick-Stack-Stone game."""
    
    def setUp(self):
        """Set up the test environment."""
        self.game = StickStackStone()
    
    def test_game_info(self):
        """Test that the game info is correctly formatted."""
        info = self.game.get_info()
        self.assertIsInstance(info, dict)
        self.assertIn('name', info)
        self.assertEqual(info['name'], 'stick-stack-stone')
        self.assertIn('description', info)
        self.assertIn('tags', info)
        self.assertIsInstance(info['tags'], list)
        self.assertIn('turns', info['tags'])
        self.assertIn('strategy', info['tags'])
        
    def test_start_game(self):
        """Test starting a new game."""
        state = self.game.start_game()
        self.assertIsInstance(state, dict)
        self.assertIn('status', state)
        self.assertEqual(state['status'], 'waiting')
        self.assertIn('message', state)
        self.assertIn('board', state)
        self.assertEqual(len(state['board']), 9)  # 3x3 tic-tac-toe board
        self.assertIn('player_turn', state)
        self.assertEqual(state['player_turn'], 1)  # Player 1 goes first
        self.assertIn('players', state)
        self.assertEqual(state['players'], {})  # No players initially
        self.assertIn('pendingMoves', state)
        self.assertEqual(state['pendingMoves'], {})  # No pending moves initially
        
    def test_invalid_move_format(self):
        """Test making an invalid move (wrong format)."""
        self.game.start_game()
        result = self.game.make_move("invalid", 1)
        self.assertIn('status', result)
        self.assertEqual(result['status'], 'error')
        self.assertIn('message', result)
        self.assertIn('invalid move', result['message'].lower())
        
    def test_invalid_move_out_of_bounds(self):
        """Test making an invalid move (out of bounds)."""
        self.game.start_game()
        result = self.game.make_move("30", 1)  # 0 is rock, but position 0 is invalid
        self.assertIn('status', result)
        self.assertEqual(result['status'], 'error')
        self.assertIn('message', result)
        self.assertIn('invalid position', result['message'].lower())
        
    def test_invalid_move_bad_throw(self):
        """Test making an invalid move (bad throw)."""
        self.game.start_game()
        result = self.game.make_move("39", 1)  # 3 is an invalid throw
        self.assertIn('status', result)
        self.assertEqual(result['status'], 'error')
        self.assertIn('message', result)
        self.assertIn('invalid throw', result['message'].lower())
        
    def test_valid_move_storage(self):
        """Test that a valid move is stored properly."""
        state = self.game.start_game()
        result = self.game.make_move("05", 1)  # Rock at position 5
        self.assertEqual(result['status'], 'waiting')
        self.assertIn('message', result)
        self.assertIn('waiting for player 2', result['message'].lower())
        
        # Check internal state to ensure move is stored
        new_state = self.game.get_state()
        self.assertIn('pendingMoves', new_state)
        self.assertIn('1', new_state['pendingMoves'])
        self.assertEqual(new_state['pendingMoves']['1'], "05")
        
    def test_both_players_move_different_squares(self):
        """Test when both players play on different empty squares."""
        self.game.start_game()
        self.game.make_move("05", 1)  # Player 1: Rock at position 5
        result = self.game.make_move("17", 2)  # Player 2: Paper at position 7
        
        self.assertEqual(result['status'], 'updated')
        
        # Get the updated state
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'rock', 'player': 1})
        self.assertEqual(state['board'][6], {'symbol': 'paper', 'player': 2})
        self.assertEqual(state['pendingMoves'], {})  # Moves should be cleared
        
    def test_player_plays_on_existing_winning(self):
        """Test when a player plays on an existing square and wins."""
        self.game.start_game()
        
        # Setup: Player 1 puts rock at position 5
        self.game.make_move("05", 1)
        self.game.make_move("06", 2)
        
        # Verify initial state
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'rock', 'player': 1})
        
        # Player 2 tries to play paper (which beats rock) at position 5
        self.game.make_move("18", 1)
        result = self.game.make_move("15", 2)
        
        # Get updated state
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'paper', 'player': 2})
        
    def test_player_plays_on_existing_losing(self):
        """Test when a player plays on an existing square and loses."""
        self.game.start_game()
        
        # Setup: Player 1 puts rock at position 5
        self.game.make_move("05", 1)
        self.game.make_move("06", 2)
        
        # Verify initial state
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'rock', 'player': 1})
        
        # Player 2 tries to play scissors (which loses to rock) at position 5
        self.game.make_move("18", 1)
        result = self.game.make_move("25", 2)
        
        # Get updated state - should remain unchanged
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'rock', 'player': 1})
        
    def test_player_plays_same_symbol(self):
        """Test when a player plays the same symbol on an existing square."""
        self.game.start_game()
        
        # Setup: Player 1 puts rock at position 5
        self.game.make_move("05", 1)
        self.game.make_move("06", 2)
        
        # Verify initial state
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'rock', 'player': 1})
        
        # Player 2 tries to play rock (same symbol) at position 5
        self.game.make_move("18", 1)
        result = self.game.make_move("05", 2)
        
        # Get updated state - should remain unchanged
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'rock', 'player': 1})
        
    def test_both_players_same_empty_square_same_symbol(self):
        """Test when both players play the same symbol on the same empty square."""
        self.game.start_game()
        
        # Both players try to play rock at position 5
        self.game.make_move("05", 1)
        result = self.game.make_move("05", 2)
        
        # Get the updated state - nothing should be on the board
        state = self.game.get_state()
        self.assertEqual(state['board'][4], None)
        
    def test_both_players_same_empty_square_player1_wins(self):
        """Test when both players play on the same empty square and player 1 wins."""
        self.game.start_game()
        
        # Player 1 plays paper, Player 2 plays rock at position 5
        self.game.make_move("15", 1)  # Paper
        result = self.game.make_move("05", 2)  # Rock
        
        # Get the updated state - paper should be on the board
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'paper', 'player': 1})
        
    def test_both_players_same_empty_square_player2_wins(self):
        """Test when both players play on the same empty square and player 2 wins."""
        self.game.start_game()
        
        # Player 1 plays rock, Player 2 plays paper at position 5
        self.game.make_move("05", 1)  # Rock
        result = self.game.make_move("15", 2)  # Paper
        
        # Get the updated state - paper should be on the board
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'paper', 'player': 2})
        
    def test_both_players_existing_square(self):
        """Test when both players play on an existing square."""
        self.game.start_game()
        
        # Setup: Player 1 puts rock at position 5
        self.game.make_move("05", 1)
        self.game.make_move("06", 2)
        
        # Verify initial state
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'rock', 'player': 1})
        
        # Both players try to play on position 5
        self.game.make_move("15", 1)  # Player 1: Paper
        result = self.game.make_move("25", 2)  # Player 2: Scissors
        
        # Paper beats rock, scissors beats paper
        # So first player 1's paper replaces rock,
        # then player 2's scissors replaces paper
        state = self.game.get_state()
        self.assertEqual(state['board'][4], {'symbol': 'scissors', 'player': 2})
        
    def test_win_conditions_horizontal(self):
        """Test winning with a horizontal line."""
        self.game.start_game()
        
        # Player 1 takes top row with rocks
        self.game.make_move("01", 1)
        self.game.make_move("14", 2)
        self.game.make_move("02", 1)
        self.game.make_move("15", 2)
        self.game.make_move("03", 1)
        
        # Get state and check for win
        state = self.game.get_state()
        self.assertEqual(state['status'], 'won')
        self.assertEqual(state['winner'], 1)
        
    def test_win_conditions_vertical(self):
        """Test winning with a vertical line."""
        self.game.start_game()
        
        # Player 2 takes first column with papers
        self.game.make_move("05", 1)
        self.game.make_move("11", 2)
        self.game.make_move("06", 1)
        self.game.make_move("14", 2)
        self.game.make_move("03", 1)
        self.game.make_move("17", 2)
        
        # Get state and check for win
        state = self.game.get_state()
        self.assertEqual(state['status'], 'won')
        self.assertEqual(state['winner'], 2)
        
    def test_win_conditions_diagonal(self):
        """Test winning with a diagonal line."""
        self.game.start_game()
        
        # Player 1 takes diagonal from top-left to bottom-right
        self.game.make_move("01", 1)
        self.game.make_move("12", 2)
        self.game.make_move("15", 1)
        self.game.make_move("13", 2)
        self.game.make_move("29", 1)
        
        # Get state and check for win
        state = self.game.get_state()
        self.assertEqual(state['status'], 'won')
        self.assertEqual(state['winner'], 1)
        
    def test_draw_game(self):
        """Test game ending in a draw."""
        self.game.start_game()
        
        # Fill the board without any wins
        # This is a specific sequence that won't result in a win
        self.game.make_move("01", 1)  # Player 1: top-left
        self.game.make_move("05", 2)  # Player 2: middle
        self.game.make_move("09", 1)  # Player 1: bottom-right
        self.game.make_move("03", 2)  # Player 2: top-right
        self.game.make_move("07", 1)  # Player 1: bottom-left
        self.game.make_move("22", 2)  # Player 2: middle-top
        self.game.make_move("06", 1)  # Player 1: middle-right
        self.game.make_move("14", 2)  # Player 2: middle-left
        self.game.make_move("08", 1)  # Player 1: bottom-middle
        
        # Get state and check for draw
        state = self.game.get_state()
        self.assertEqual(state['status'], 'draw')
        self.assertNotIn('winner', state)


if __name__ == '__main__':
    unittest.main()

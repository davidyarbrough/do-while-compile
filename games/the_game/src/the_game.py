#!/usr/bin/env python3
"""
The Game - A reference game for doWhileCompile

This is a simple reference game with only one rule:
As soon as you play, you lose. That's it. You just lost The Game.
"""

from typing import Dict, Any, List
from games.game_interface import GameInterface


class TheGame(GameInterface):
    """
    Implementation of 'The Game'
    
    The rules are simple: as soon as a client plays "the-game", they lose.
    Players have the options to either [Q]uit or [R]eplay.
    If they replay, they lose again.
    """
    
    @property
    def name(self) -> str:
        """
        Returns the name of the game.
        
        Returns:
            str: The name of the game.
        """
        return "the-game"
    
    @property
    def description(self) -> str:
        """
        Returns a description of the game.
        
        Returns:
            str: A short description of the game.
        """
        return "The Game: As soon as you play it, you lose. Sorry about that."
    
    @property
    def tags(self) -> List[str]:
        """
        Returns a list of tags that describe the game.
        
        Returns:
            List[str]: A list of tags that describe the game.
        """
        return ["simple", "reference", "joke", "no-skill", "instant"]
    
    def __init__(self):
        """Initialize the game state"""
        self._state = {
            'status': 'not_started',
            'message': 'The Game has not started yet.',
            'options': {
                'Q': 'Quit',
                'R': 'Replay'
            }
        }
    
    def start(self) -> Dict[str, Any]:
        """
        Starts a new game and returns the initial game state.
        As per the rules, the player automatically loses.
        
        Returns:
            Dict[str, Any]: The initial game state.
        """
        self._state = {
            'status': 'lost',
            'message': 'You have played The Game. You lose. Sorry about that.',
            'options': {
                'Q': 'Quit',
                'R': 'Replay'
            }
        }
        return self.get_state()
    
    def process_move(self, move: str) -> Dict[str, Any]:
        """
        Processes a player's move and returns the updated game state.
        
        Args:
            move (str): The player's move.
            
        Returns:
            Dict[str, Any]: The updated game state.
        """
        # Handle the 'Quit' option
        if move == 'Q':
            self._state = {
                'status': 'quit',
                'message': 'You have quit The Game.',
                'options': {}
            }
        # Handle the 'Replay' option
        elif move == 'R':
            self._state = {
                'status': 'lost',
                'message': 'You have played The Game again. You lose. Again.',
                'options': {
                    'Q': 'Quit',
                    'R': 'Replay'
                }
            }
        # Handle invalid moves
        else:
            self._state = {
                'status': 'error',
                'message': f"Invalid move '{move}'. Please choose one of the options: [Q]uit or [R]eplay.",
                'options': {
                    'Q': 'Quit',
                    'R': 'Replay'
                }
            }
        
        return self.get_state()
    
    def get_state(self) -> Dict[str, Any]:
        """
        Returns the current game state.
        
        Returns:
            Dict[str, Any]: The current game state.
        """
        return self._state

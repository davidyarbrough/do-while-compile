#!/usr/bin/env python3
"""
Game Interface for doWhileCompile

This module defines the base interface that all games must implement
to work with the doWhileCompile client-server framework.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List


class GameInterface(ABC):
    """
    Abstract base class that defines the interface for all games.
    
    All games must implement these methods to be compatible with
    the doWhileCompile client-server framework.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Returns the name of the game.
        
        Returns:
            str: The name of the game.
        """
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """
        Returns a description of the game.
        
        Returns:
            str: A short description of the game.
        """
        pass
    
    @property
    @abstractmethod
    def tags(self) -> List[str]:
        """
        Returns a list of tags that describe the game.
        
        These tags can be used by clients to filter or categorize games.
        
        Returns:
            List[str]: A list of tags that describe the game.
        """
        pass
    
    @abstractmethod
    def start(self) -> Dict[str, Any]:
        """
        Starts a new game and returns the initial game state.
        
        Returns:
            Dict[str, Any]: The initial game state.
        """
        pass
    
    @abstractmethod
    def process_move(self, move: str) -> Dict[str, Any]:
        """
        Processes a player's move and returns the updated game state.
        
        Args:
            move (str): The player's move.
            
        Returns:
            Dict[str, Any]: The updated game state.
        """
        pass
    
    @abstractmethod
    def get_state(self) -> Dict[str, Any]:
        """
        Returns the current game state.
        
        Returns:
            Dict[str, Any]: The current game state.
        """
        pass

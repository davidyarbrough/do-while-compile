#!/usr/bin/env python3
"""
Client module for the doWhileCompile framework.
This provides the core functionality for connecting to the server and interacting with games.
"""

import socket
import json
import logging
from typing import Dict, List, Any, Optional, Union

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class GameClient:
    """Client for interacting with the doWhileCompile game server."""
    
    def __init__(self, host: str = 'localhost', port: int = 7654, buffer_size: int = 4096):
        """Initialize the client with server details."""
        self.host = host
        self.port = port
        self.buffer_size = buffer_size
        self.socket = None
        self.current_game = None
        logger.info(f"Client initialized with server at {host}:{port}")
    
    def connect(self) -> bool:
        """
        Connect to the server.
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            # Create a socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Connect to the server
            self.socket.connect((self.host, self.port))
            logger.info(f"Connected to server at {self.host}:{self.port}")
            return True
        
        except socket.error as e:
            logger.error(f"Failed to connect to server: {e}")
            return False
    
    def _send_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send a request to the server and return the response.
        
        Args:
            request: Dictionary containing the request to send
            
        Returns:
            Response from the server as a dictionary
            
        Raises:
            ConnectionError: If there's an issue with the connection
        """
        if not self.socket:
            logger.error("Not connected to server")
            raise ConnectionError("Not connected to server")
        
        try:
            # Convert request to JSON string and encode as bytes
            request_json = json.dumps(request)
            self.socket.send(request_json.encode('utf-8'))
            
            # Receive the response
            response_bytes = self.socket.recv(self.buffer_size)
            if not response_bytes:
                logger.error("Server closed connection")
                raise ConnectionError("Server closed connection")
            
            # Decode and parse the response
            response_json = response_bytes.decode('utf-8')
            response = json.loads(response_json)
            
            logger.debug(f"Received response: {response}")
            return response
        
        except (socket.error, json.JSONDecodeError) as e:
            logger.error(f"Error communicating with server: {e}")
            raise ConnectionError(f"Error communicating with server: {e}")
    
    def list_games(self) -> List[Dict[str, Any]]:
        """
        Get a list of available games from the server.
        
        Returns:
            List of game dictionaries, each containing name, description, and tags
        """
        try:
            # Create and send the request
            request = {"command": "list_games"}
            response = self._send_request(request)
            
            # Parse the response
            if response.get("status") == "success" and "games" in response:
                return response["games"]
            else:
                logger.warning(f"Failed to get game list: {response}")
                return []
        
        except ConnectionError:
            logger.error("Connection error when listing games")
            return []
    
    def start_game(self, game_name: str) -> Dict[str, Any]:
        """
        Start a game on the server.
        
        Args:
            game_name: Name of the game to start
            
        Returns:
            Game state dictionary with status, message, and available options
        """
        try:
            # Remember the current game
            self.current_game = game_name
            
            # Create and send the request
            request = {"command": "start_game", "game_name": game_name}
            return self._send_request(request)
        
        except ConnectionError:
            logger.error(f"Connection error when starting game: {game_name}")
            return {"status": "error", "message": "Connection error"}
    
    def make_move(self, move: str) -> Dict[str, Any]:
        """
        Make a move in the current game.
        
        Args:
            move: The move to make, typically a single letter or command
            
        Returns:
            Updated game state dictionary
        """
        try:
            # Create and send the request
            request = {"command": "make_move", "move": move}
            return self._send_request(request)
        
        except ConnectionError:
            logger.error(f"Connection error when making move: {move}")
            return {"status": "error", "message": "Connection error"}
    
    def get_state(self) -> Dict[str, Any]:
        """
        Get the current state of the game.
        
        Returns:
            Current game state dictionary
        """
        try:
            # Create and send the request
            request = {"command": "get_state"}
            return self._send_request(request)
        
        except ConnectionError:
            logger.error("Connection error when getting game state")
            return {"status": "error", "message": "Connection error"}
    
    def download_game(self, game_name: str) -> Dict[str, Any]:
        """
        Download a game's source code from the server.
        
        Args:
            game_name: Name of the game to download
            
        Returns:
            Dictionary containing game source and metadata
        """
        try:
            # Create and send the request
            request = {"command": "download_game", "game_name": game_name}
            return self._send_request(request)
        
        except ConnectionError:
            logger.error(f"Connection error when downloading game: {game_name}")
            return {"status": "error", "message": "Connection error"}
    
    def disconnect(self) -> None:
        """Disconnect from the server."""
        if self.socket:
            try:
                self.socket.close()
                logger.info("Disconnected from server")
            except socket.error as e:
                logger.error(f"Error when disconnecting: {e}")
            finally:
                self.socket = None
                self.current_game = None

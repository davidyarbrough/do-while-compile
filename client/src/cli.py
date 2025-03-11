#!/usr/bin/env python3
"""
Command-line interface for the doWhileCompile client.
Provides a terminal interface for connecting to a server and playing games.
"""

import sys
import os
import argparse
import logging
from typing import Optional, List, Dict, Any, Union

# Add project root to path for imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, project_root)

# Import the client module
from client.src.client import GameClient

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class CLI:
    """Command-line interface for the doWhileCompile client."""
    
    def __init__(self, host: str = 'localhost', port: int = 7654, client: Optional[GameClient] = None):
        """
        Initialize the CLI with server details.
        
        Args:
            host: Server hostname or IP
            port: Server port
            client: Optional pre-configured GameClient instance
        """
        self.host = host
        self.port = port
        self.client = client if client else GameClient(host=host, port=port)
        self.connected = False
    
    def connect(self) -> bool:
        """
        Connect to the server.
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        self.connected = self.client.connect()
        if self.connected:
            print(f"Connected to server at {self.host}:{self.port}")
        else:
            print(f"Failed to connect to server at {self.host}:{self.port}")
        return self.connected
    
    def list_games(self) -> None:
        """List available games from the server."""
        if not self.connected and not self.connect():
            return
        
        games = self.client.list_games()
        
        if not games:
            print("No games available on the server.")
            return
        
        print("\nAvailable Games:")
        print("-" * 50)
        for game in games:
            print(f"Name: {game['name']}")
            print(f"Description: {game['description']}")
            print(f"Tags: {', '.join(game['tags'])}")
            print("-" * 50)
    
    def play_game(self) -> None:
        """Play a game from the server."""
        if not self.connected and not self.connect():
            return
        
        # Get available games
        games = self.client.list_games()
        if not games:
            print("No games available on the server.")
            return
        
        # Display available games
        print("\nAvailable Games:")
        for i, game in enumerate(games, 1):
            print(f"{i}. {game['name']} - {game['description']}")
        
        # Get game selection
        game_choice = input("\nEnter game name or number to play (or 'back' to return): ")
        if game_choice.lower() == 'back':
            return
        
        # Convert number choice to game name
        try:
            if game_choice.isdigit():
                index = int(game_choice) - 1
                if 0 <= index < len(games):
                    game_name = games[index]['name']
                else:
                    print("Invalid game number.")
                    return
            else:
                game_name = game_choice
        except (ValueError, IndexError):
            print("Invalid selection.")
            return
        
        print(f"\nStarting game: {game_name}")
        
        # Start the game
        game_state = self.client.start_game(game_name)
        
        # Check for error
        if game_state.get("status") == "error":
            print(f"Error: {game_state.get('message', 'Unknown error')}")
            return
        
        # Game loop
        while True:
            # Display game state
            print(f"\n{game_state.get('message', '')}")
            
            # Check if game is over
            status = game_state.get("status", "")
            if status in ["won", "lost", "quit"]:
                print(f"Game {status}!")
                break
            
            # Display available options
            options = game_state.get("options", {})
            if options:
                print("\nOptions:")
                for key, description in options.items():
                    print(f"{key} - {description}")
            
            # Get player's move
            player_move = input("\nEnter your move (or 'quit' to exit): ")
            if player_move.lower() == 'quit':
                print("Quitting game...")
                break
            
            # Make the move
            game_state = self.client.make_move(player_move)
            
            # Check for error
            if game_state.get("status") == "error":
                print(f"Error: {game_state.get('message', 'Unknown error')}")
                continue
    
    def display_help(self) -> None:
        """Display help information for the CLI."""
        print("\ndoWhileCompile Client Help")
        print("=" * 30)
        print("Commands:")
        print("  connect    - Connect to the server")
        print("  list       - List available games")
        print("  play       - Play a game")
        print("  help       - Display this help message")
        print("  quit       - Exit the client")
        print("\nGame Controls:")
        print("  Each game has its own controls, which will be displayed during play.")
        print("  You can always type 'quit' to exit a game.")
    
    def run(self) -> None:
        """Run the main CLI loop."""
        print("\nWelcome to doWhileCompile Client")
        print("=" * 30)
        
        # Try to connect automatically
        if not self.connected:
            self.connect()
        
        # Main command loop
        while True:
            command = input("\nEnter command (type 'help' for info): ").lower()
            
            if command == "connect":
                self.connect()
            
            elif command == "list":
                self.list_games()
            
            elif command == "play":
                self.play_game()
            
            elif command == "help":
                self.display_help()
            
            elif command in ["quit", "exit", "q"]:
                if self.connected:
                    self.client.disconnect()
                print("Goodbye!")
                break
            
            else:
                print(f"Unknown command: '{command}'. Type 'help' for available commands.")


def main():
    """Main entry point for the CLI."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="doWhileCompile client")
    parser.add_argument("--host", default="localhost", help="Server hostname or IP")
    parser.add_argument("--port", type=int, default=7654, help="Server port")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                        help="Logging level")
    
    args = parser.parse_args()
    
    # Configure logging level
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    
    # Create and run the CLI
    cli = CLI(host=args.host, port=args.port)
    try:
        cli.run()
    except KeyboardInterrupt:
        print("\nExiting due to keyboard interrupt")
        if cli.connected:
            cli.client.disconnect()
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        if cli.connected:
            cli.client.disconnect()
        sys.exit(1)


if __name__ == "__main__":
    main()

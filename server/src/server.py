#!/usr/bin/env python3
"""
Game Server for doWhileCompile

This module implements the server that hosts games and handles client connections.
"""

import os
import sys
import socket
import threading
import json
import time
import signal
from typing import Dict, Any, Optional, List

# Add the project root to the Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, project_root)

from server.src.game_manager import GameManager


class ClientHandler(threading.Thread):
    """
    Handles communication with a single client.
    
    Each client connection is managed by its own handler thread, which processes
    requests and manages game state for the client.
    """
    
    def __init__(self, client_socket, client_address, server):
        """
        Initialize the client handler.
        
        Args:
            client_socket (socket.socket): The socket for communication with the client.
            client_address (tuple): The client's address information.
            server (GameServer): The parent server instance.
        """
        super().__init__()
        self.socket = client_socket
        self.address = client_address
        self.server = server
        self.running = True
        self.current_game = None
        self.current_game_name = None
        self.buffer_size = 4096
        self.daemon = True  # Thread will close when the main program exits
    
    def run(self):
        """
        Main thread execution loop for handling client communication.
        """
        print(f"New client connected: {self.address}")
        
        try:
            while self.running:
                # Receive data from the client
                data = self.socket.recv(self.buffer_size)
                
                # If no data, client has disconnected
                if not data:
                    break
                
                # Process the request
                request_str = data.decode('utf-8')
                response = self.process_request(request_str)
                
                # Send the response back to the client
                self.socket.send(response.encode('utf-8'))
        
        except Exception as e:
            print(f"Error handling client {self.address}: {e}")
        
        finally:
            # Clean up the connection
            print(f"Client disconnected: {self.address}")
            self.socket.close()
            self.running = False
    
    def process_request(self, request_str: str) -> str:
        """
        Process a client request and generate a response.
        
        Args:
            request_str (str): The JSON-encoded request from the client.
            
        Returns:
            str: A JSON-encoded response to send back to the client.
        """
        try:
            # Parse the request
            request = json.loads(request_str)
            
            # Check that the request has a command field
            if 'command' not in request:
                return json.dumps({
                    "status": "error",
                    "message": "Invalid request format: missing command"
                })
            
            # Process the command
            command = request['command']
            
            if command == 'list_games':
                return self.handle_list_games()
            
            elif command == 'start_game':
                if 'game_name' not in request:
                    return json.dumps({
                        "status": "error",
                        "message": "Missing game_name parameter"
                    })
                return self.handle_start_game(request['game_name'])
            
            elif command == 'make_move':
                if 'move' not in request:
                    return json.dumps({
                        "status": "error",
                        "message": "Missing move parameter"
                    })
                return self.handle_make_move(request['move'])
            
            elif command == 'get_state':
                return self.handle_get_state()
            
            elif command == 'download_game':
                if 'game_name' not in request:
                    return json.dumps({
                        "status": "error",
                        "message": "Missing game_name parameter"
                    })
                return self.handle_download_game(request['game_name'])
            
            else:
                return json.dumps({
                    "status": "error",
                    "message": f"Unknown command: {command}"
                })
        
        except json.JSONDecodeError:
            return json.dumps({
                "status": "error",
                "message": "Invalid JSON format"
            })
        
        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"Server error: {str(e)}"
            })
    
    def handle_list_games(self) -> str:
        """
        Handle a request to list available games.
        
        Returns:
            str: A JSON-encoded response with the list of games.
        """
        games = self.server.game_manager.get_available_games()
        return json.dumps({"status": "success", "games": games})
    
    def handle_start_game(self, game_name: str) -> str:
        """
        Handle a request to start a game.
        
        Args:
            game_name (str): The name of the game to start.
            
        Returns:
            str: A JSON-encoded response with the initial game state.
        """
        # Get an instance of the requested game
        game_instance = self.server.game_manager.get_game_instance(game_name)
        
        if not game_instance:
            return json.dumps({
                "status": "error",
                "message": f"Game not found: {game_name}"
            })
        
        # Store the game instance and name
        self.current_game = game_instance
        self.current_game_name = game_name
        
        # Start the game and get the initial state
        initial_state = game_instance.start()
        
        # Return the initial state as the response
        return json.dumps(initial_state)
    
    def handle_make_move(self, move: str) -> str:
        """
        Handle a request to make a move in the current game.
        
        Args:
            move (str): The move to make.
            
        Returns:
            str: A JSON-encoded response with the updated game state.
        """
        # Check that a game is in progress
        if not self.current_game:
            return json.dumps({
                "status": "error",
                "message": "No game in progress"
            })
        
        # Process the move and get the updated state
        updated_state = self.current_game.process_move(move)
        
        # Return the updated state as the response
        return json.dumps(updated_state)
    
    def handle_get_state(self) -> str:
        """
        Handle a request to get the current game state.
        
        Returns:
            str: A JSON-encoded response with the current game state.
        """
        # Check that a game is in progress
        if not self.current_game:
            return json.dumps({
                "status": "error",
                "message": "No game in progress"
            })
        
        # Get the current state
        current_state = self.current_game.get_state()
        
        # Return the current state as the response
        return json.dumps(current_state)
    
    def handle_download_game(self, game_name: str) -> str:
        """
        Handle a request to download a game file.
        
        Args:
            game_name (str): The name of the game to download.
            
        Returns:
            str: A JSON-encoded response with the game file content.
        """
        # Check if the game exists
        games = self.server.game_manager.get_available_games()
        game_info = None
        
        for game in games:
            if game['name'] == game_name:
                game_info = game
                break
        
        if not game_info:
            return json.dumps({
                "status": "error",
                "message": f"Game not found: {game_name}"
            })
        
        # Get the game file path
        game_file_path = os.path.join(self.server.game_manager.games_dir, game_info['file'])
        
        # Read the game file content
        try:
            with open(game_file_path, 'r') as f:
                file_content = f.read()
            
            # Return the file content
            return json.dumps({
                "status": "success",
                "game_name": game_name,
                "file_name": game_info['file'],
                "content": file_content
            })
        
        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"Error reading game file: {str(e)}"
            })


class GameServer:
    """
    Game server for doWhileCompile.
    
    This class manages the server socket, listens for client connections,
    and creates handler threads for each client.
    """
    
    def __init__(self, host='0.0.0.0', port=7654, games_dir=None, interactive=False):
        """
        Initialize the game server.
        
        Args:
            host (str, optional): The hostname or IP address to bind to.
                Default is '0.0.0.0' (all available interfaces).
            port (int, optional): The port to listen on. Default is 7654.
            games_dir (str, optional): The directory containing game files.
                If None, uses the default games directory.
            interactive (bool, optional): Whether to run in interactive mode with
                dashboard display. Default is False.
        """
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
        self.clients = []
        self.game_manager = GameManager(games_dir)
        self.main_thread = None
        self.interactive = interactive
        self.guest_names = {}  # Maps client address to guest name
        self.next_guest_id = 1
        self.dashboard_thread = None
    
    def start(self):
        """
        Start the server and begin listening for client connections.
        """
        # Create the server socket
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            # Bind to the host and port
            self.socket.bind((self.host, self.port))
            
            # If port was 0, get the assigned port
            if self.port == 0:
                self.port = self.socket.getsockname()[1]
            
            # Start listening for connections
            self.socket.listen(5)
            self.running = True
            
            print(f"Server listening on {self.host}:{self.port}")
            
            # Discover available games
            print("Scanning for games...")
            self.game_manager.discover_games()
            
            # Start the dashboard thread if in interactive mode
            if self.interactive:
                self._start_dashboard()
            
            # Accept connections in the main thread
            while self.running:
                try:
                    # Accept a client connection
                    client_socket, client_address = self.socket.accept()
                    
                    # Create a handler for the client
                    handler = ClientHandler(client_socket, client_address, self)
                    self.clients.append(handler)
                    
                    # Assign a guest name to the client
                    client_key = client_address[0] + ':' + str(client_address[1])
                    self.guest_names[client_key] = f"guest{self.next_guest_id}"
                    self.next_guest_id += 1
                    
                    # If in interactive mode, log the connection
                    if self.interactive:
                        guest_name = self.guest_names[client_key]
                        print(f"\n\033[1;32m[+] Client connected: {guest_name} ({client_address[0]}:{client_address[1]})\033[0m")
                        self._display_client_list()
                    
                    # Start the handler thread
                    handler.start()
                
                except OSError:
                    # Socket was closed
                    break
        
        except Exception as e:
            print(f"Server error: {e}")
        
        finally:
            self.stop()
    
    def stop(self):
        """
        Stop the server and close all connections.
        """
        self.running = False
        
        # Close all client connections
        for client in self.clients:
            if client.running:
                client.running = False
        
        # Close the server socket
        if self.socket:
            self.socket.close()
            self.socket = None
        
        print("Server stopped.")
    
    def _start_dashboard(self):
        """
        Start the dashboard thread that periodically displays connected clients.
        """
        self.dashboard_thread = threading.Thread(target=self._dashboard_loop)
        self.dashboard_thread.daemon = True
        self.dashboard_thread.start()
        
        # Display initial dashboard
        print("\n\033[1;36m=== doWhileCompile Interactive Server ===\033[0m")
        print("\033[1;33mPress Ctrl+C to quit\033[0m")
        print(f"\033[1;37mServer listening on {self.host}:{self.port}\033[0m")
        print("\033[1;37mAvailable games:\033[0m")
        for name, game_info in self.game_manager.games.items():
            print(f"  \033[1;37m• {game_info['name']} ({', '.join(game_info['tags'])})\033[0m")
        print("\n\033[1;35m=== Connected Clients ===\033[0m")
        self._display_client_list()
    
    def _dashboard_loop(self):
        """
        Periodically update the client list display and clean up disconnected clients.
        """
        refresh_interval = 10  # seconds
        while self.running:
            # Clean up disconnected clients
            self._clean_disconnected_clients()
            
            # Sleep for a while
            time.sleep(refresh_interval)
            
            # Refresh the client list display if there are changes
            if self.clients:
                self._display_client_list()
    
    def _clean_disconnected_clients(self):
        """
        Remove disconnected clients from the list.
        """
        disconnected = []
        for client in self.clients:
            if not client.running:
                disconnected.append(client)
                # Log the disconnection
                if self.interactive:
                    client_key = client.address[0] + ':' + str(client.address[1])
                    guest_name = self.guest_names.get(client_key, "Unknown")
                    print(f"\n\033[1;31m[-] Client disconnected: {guest_name} ({client.address[0]}:{client.address[1]})\033[0m")
        
        # Remove disconnected clients
        for client in disconnected:
            self.clients.remove(client)
    
    def _display_client_list(self):
        """
        Display a list of connected clients with their guest names and status.
        """
        if not self.interactive:
            return
        
        print("\n\033[1;35m=== Connected Clients ===\033[0m")
        
        if not self.clients:
            print("  \033[1;37mNo clients connected\033[0m")
            return
        
        # Sort clients by guest name
        sorted_clients = []
        for client in self.clients:
            if client.running:
                client_key = client.address[0] + ':' + str(client.address[1])
                guest_name = self.guest_names.get(client_key, f"guest{len(sorted_clients)+1}")
                
                # Update guest name if not already assigned
                if client_key not in self.guest_names:
                    self.guest_names[client_key] = guest_name
                
                game_info = f" - Playing: {client.current_game_name}" if client.current_game_name else ""
                sorted_clients.append((guest_name, client, game_info))
        
        # Sort by guest name
        sorted_clients.sort(key=lambda x: x[0])
        
        # Display the clients
        for guest_name, client, game_info in sorted_clients:
            status = "ACTIVE"
            print(f"  \033[1;32m{guest_name}\033[0m ({client.address[0]}:{client.address[1]}){game_info} - {status}")
    
    def start_in_thread(self):
        """
        Start the server in a separate thread.
        """
        self.main_thread = threading.Thread(target=self.start)
        self.main_thread.daemon = True
        self.main_thread.start()
    
    def wait_for_shutdown(self):
        """
        Wait for a keyboard interrupt to shut down the server.
        """
        try:
            while self.running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\nShutting down server...")
            self.stop()


def main():
    """
    Main entry point for the server.
    """
    # Parse command line arguments
    import argparse
    parser = argparse.ArgumentParser(description='doWhileCompile Game Server')
    parser.add_argument('--host', type=str, default='0.0.0.0',
                        help='Hostname or IP address to bind to')
    parser.add_argument('--port', type=int, default=7654,
                        help='Port to listen on')
    parser.add_argument('--games-dir', type=str, default=None,
                        help='Directory containing game files')
    parser.add_argument('--interactive', action='store_true',
                        help='Run in interactive mode with client dashboard')
    args = parser.parse_args()
    
    # Create and start the server
    server = GameServer(host=args.host, port=args.port, games_dir=args.games_dir,
                       interactive=args.interactive)
    
    # Handle signals for graceful shutdown
    def signal_handler(sig, frame):
        print("\nReceived shutdown signal, stopping server...")
        server.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start the server
    server.start()


if __name__ == '__main__':
    main()

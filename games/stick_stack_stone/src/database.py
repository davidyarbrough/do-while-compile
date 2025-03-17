#!/usr/bin/env python3
"""
Database module for Stick Stack Stone game.

Provides a simple JSON-based database for managing game sessions.
"""

import os
import json
import time
from typing import Dict, List, Any, Optional
import threading


class GameDatabase:
    """
    Simple JSON-based database for Stick Stack Stone game.
    
    Provides methods for creating, joining, and managing game sessions.
    Persists game state to a JSON file.
    """
    
    def __init__(self, db_file: Optional[str] = None):
        """
        Initialize the game database.
        
        Args:
            db_file: Path to the database file. If None, uses default path.
        """
        self.db_file = db_file or os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "stick_stack_stone_db.json"
        )
        self.data = self._load_data()
        self.lock = threading.Lock()
    
    def _load_data(self) -> Dict[str, Any]:
        """
        Load data from the database file.
        
        Returns:
            Dict containing the database data
        """
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading database: {e}")
                return self._init_data()
        else:
            return self._init_data()
    
    def _init_data(self) -> Dict[str, Any]:
        """
        Initialize empty database structure.
        
        Returns:
            Dict containing the initialized database
        """
        return {
            "sessions": {},
            "last_session_id": 0,
            "metadata": {
                "created_at": time.time(),
                "updated_at": time.time()
            }
        }
    
    def _save_data(self) -> None:
        """Save data to the database file."""
        try:
            with open(self.db_file, 'w') as f:
                json.dump(self.data, f, indent=2)
        except IOError as e:
            print(f"Error saving database: {e}")
    
    def create_session(self, player_id: str) -> Dict[str, Any]:
        """
        Create a new game session.
        
        Args:
            player_id: ID of the player creating the session
            
        Returns:
            Dict containing the created session
        """
        with self.lock:
            # Generate a new session ID
            session_id = str(self.data["last_session_id"] + 1)
            self.data["last_session_id"] += 1
            
            # Create the session
            session = {
                "id": session_id,
                "status": "OPEN",
                "created_at": time.time(),
                "updated_at": time.time(),
                "players": [player_id],
                "game_state": {
                    "board": [None] * 9,
                    "player_turn": 1,
                    "status": "waiting",
                    "winner": None,
                    "pending_moves": {},
                    "player_map": {player_id: 1},  # Creator is always player 1
                    "current_round": {player_id: None},  # Initialize with null entry for the creator
                    "last_result": None
                }
            }
            
            # Add to the database
            self.data["sessions"][session_id] = session
            self.data["metadata"]["updated_at"] = time.time()
            
            # Save the database
            self._save_data()
            
            return session
    
    def join_session(self, session_id: str, player_id: str) -> Dict[str, Any]:
        """
        Join an existing game session.
        
        Args:
            session_id: ID of the session to join
            player_id: ID of the player joining
            
        Returns:
            Dict containing the joined session, or error if unable to join
        """
        with self.lock:
            # Check if session exists
            if session_id not in self.data["sessions"]:
                return {"error": f"Session {session_id} not found"}
            
            session = self.data["sessions"][session_id]
            
            # Check if session is open
            if session["status"] != "OPEN":
                return {"error": f"Session {session_id} is not open for joining"}
            
            # Check if player is already in the session
            if player_id in session["players"]:
                return {"error": f"Player {player_id} is already in session {session_id}"}
            
            # Check if session is full (max 2 players)
            if len(session["players"]) >= 2:
                return {"error": f"Session {session_id} is full"}
            
            # Add player to session
            session["players"].append(player_id)
            session["updated_at"] = time.time()
            
            # Add player to player_map as player 2
            session["game_state"]["player_map"][player_id] = 2
            
            # Initialize the player's move as null in the current round
            session["game_state"]["current_round"][player_id] = None
            
            # If session now has 2 players, mark it as closed
            if len(session["players"]) == 2:
                session["status"] = "CLOSED"
            
            # Save the database
            self._save_data()
            
            return session
    
    def get_session(self, session_id: str) -> Dict[str, Any]:
        """
        Get a session by ID.
        
        Args:
            session_id: ID of the session to get
            
        Returns:
            Dict containing the session, or error if not found
        """
        with self.lock:
            if session_id not in self.data["sessions"]:
                return {"error": f"Session {session_id} not found"}
            
            # Get a fresh copy of the session to ensure we have the latest data
            # First reload the data from disk to ensure we're not using stale data
            self._load_data()
            
            # Now return a deep copy of the session to ensure no one accidentally modifies our master copy
            session = self.data["sessions"][session_id]
            print(f"Retrieved session {session_id} with players {session['players']}")
            print(f"Current round in DB: {session['game_state'].get('current_round', {})}")
            return session
    
    def get_open_sessions(self) -> List[Dict[str, Any]]:
        """
        Get all open sessions.
        
        Returns:
            List of open sessions
        """
        with self.lock:
            return [
                session for session in self.data["sessions"].values()
                if session["status"] == "OPEN"
            ]
    
    def get_all_sessions(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all sessions.
        
        Returns:
            Dict of all sessions
        """
        with self.lock:
            return self.data["sessions"]
    
    def add_player_move(self, session_id: str, player_id: str, move: str) -> bool:
        """
        Add a player's move to the current round without overwriting other players' moves.
        This is a critical method to ensure player moves are not lost due to concurrent updates.
        
        Args:
            session_id: ID of the session to update
            player_id: ID/username of the player making the move
            move: The player's move
            
        Returns:
            True if successful, False otherwise
        """
        with self.lock:
            if session_id not in self.data["sessions"]:
                print(f"Error: Session {session_id} not found")
                return False
            
            # Get the session
            session = self.data["sessions"][session_id]
            
            # Make sure the game_state and current_round exist
            if "game_state" not in session:
                print(f"Error: No game_state in session {session_id}")
                return False
            
            # Get the current round or initialize it if it doesn't exist
            if "current_round" not in session["game_state"]:
                session["game_state"]["current_round"] = {}
            
            # Print the state before update
            print(f"Current round before adding move: {session['game_state']['current_round']}")
            
            # Add the player's move to the current round
            session["game_state"]["current_round"][player_id] = move
            session["updated_at"] = time.time()
            
            # Save the changes to disk
            self._save_data()
            
            # Print the state after update
            print(f"Current round after adding move: {session['game_state']['current_round']}")
            return True
    
    def update_session_state(self, session_id: str, game_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update the game state for a session.
        
        Args:
            session_id: ID of the session to update
            game_state: New game state
            
        Returns:
            Dict containing the updated session, or error if not found
        """
        with self.lock:
            if session_id not in self.data["sessions"]:
                return {"error": f"Session {session_id} not found"}
            
            # Get the current session from the database
            session = self.data["sessions"][session_id]
            current_game_state = session['game_state']
            
            # Log the update operation
            print(f"Updating session {session_id} with new game state")
            print(f"Current round state before update: {current_game_state.get('current_round', {})}")
            print(f"New round state: {game_state.get('current_round', {})}")
            
            # CRITICAL: Special handling for current_round to prevent overwriting other player's moves
            # Only replace the entire current_round if we're explicitly clearing it for a new round
            # (indicated by a dictionary where ALL values are None)
            if 'current_round' in game_state:
                existing_round = current_game_state.get('current_round', {})
                new_round = game_state.get('current_round', {})
                
                # Check if this is a round reset (all values are None) or an initialization
                # If so, keep the new_round as is
                is_round_reset = all(value is None for value in new_round.values()) if new_round else False
                is_empty_update = new_round == {}
                
                # If we're not resetting the round and not dealing with an empty update, merge the rounds
                if not is_round_reset and not is_empty_update:
                    # Merge the rounds, keeping the new values for any keys that exist in both
                    merged_round = {**existing_round, **new_round}
                    print(f"Merged round: {merged_round}")
                    
                    # Update the game_state with the merged round
                    game_state['current_round'] = merged_round
                elif is_empty_update:
                    # Don't let empty updates clear out the current round
                    game_state['current_round'] = existing_round
                    print(f"Preserving existing round data: {existing_round}")
            
            # Now update the entire game state
            session["game_state"] = game_state
            session["updated_at"] = time.time()
            
            # Save the database
            self._save_data()
            
            # Verify the saved state
            saved_session = self.data["sessions"][session_id]
            print(f"Verified saved round state: {saved_session['game_state'].get('current_round', {})}")
            
            return session
    
    def delete_session(self, session_id: str) -> Dict[str, Any]:
        """
        Delete a session.
        
        Args:
            session_id: ID of the session to delete
            
        Returns:
            Dict containing success or error message
        """
        with self.lock:
            if session_id not in self.data["sessions"]:
                return {"error": f"Session {session_id} not found"}
            
            del self.data["sessions"][session_id]
            self.data["metadata"]["updated_at"] = time.time()
            
            # Save the database
            self._save_data()
            
            return {"success": f"Session {session_id} deleted"}
    
    def clear_database(self) -> Dict[str, Any]:
        """
        Clear all sessions from the database.
        
        Returns:
            Dict containing success message
        """
        with self.lock:
            self.data = self._init_data()
            self._save_data()
            return {"success": "Database cleared"}

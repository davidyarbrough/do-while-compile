# ADR 001: Game-Server API Specification

## Status

Proposed

## Context

The doWhileCompile platform requires a consistent interface between the central server and individual game implementations. Currently, each game may implement its own approach to handling sessions, player management, and state tracking, which leads to inconsistencies and maintenance challenges. 

We need to standardize these interfaces to:
1. Make it easier to develop new games
2. Ensure consistency in how games handle common operations
3. Enable the server to manage game sessions uniformly
4. Support features like high scores, statistics, and monitoring across all games

## Decision

We will define a standard Game-Server API that all games must implement. This API will contain both mandatory and optional methods to handle common game lifecycle operations.

### Core Game Interface

All games must implement the following interface:

```python
class GameInterface:
    @property
    def name(self) -> str:
        """Returns the name of the game."""
        pass
        
    @property
    def description(self) -> str:
        """Returns a description of the game."""
        pass
        
    @property
    def tags(self) -> List[str]:
        """Returns a list of tags that describe the game."""
        pass
        
    def get_info(self) -> Dict[str, Any]:
        """Return information about the game (metadata)."""
        pass
        
    def start(self) -> Dict[str, Any]:
        """Start a new game session and return initial state."""
        pass
        
    def process_move(self, move: str) -> Dict[str, Any]:
        """Process a player's move and return updated game state."""
        pass
        
    def get_state(self, player_id: Optional[str] = None) -> Dict[str, Any]:
        """Return the current game state, possibly filtered for a specific player."""
        pass
```

### Session Management API

The following methods will standardize session management across games:

```python
class GameDatabaseInterface:
    def create_session(self, player_id: str) -> Dict[str, Any]:
        """Create a new game session."""
        pass
        
    def join_session(self, session_id: str, player_id: str) -> Dict[str, Any]:
        """Join an existing game session."""
        pass
        
    def get_session(self, session_id: str) -> Dict[str, Any]:
        """Get session by ID."""
        pass
        
    def get_open_sessions(self) -> List[Dict[str, Any]]:
        """Get all open (joinable) sessions."""
        pass
        
    def get_all_sessions(self) -> Dict[str, Dict[str, Any]]:
        """Get all sessions."""
        pass
        
    def add_player_move(self, session_id: str, player_id: str, move: str) -> bool:
        """Add a player's move to a session."""
        pass
        
    def update_session_state(self, session_id: str, game_state: Dict[str, Any]) -> Dict[str, Any]:
        """Update game state for a session."""
        pass
        
    def delete_session(self, session_id: str) -> Dict[str, Any]:
        """Delete a session."""
        pass
        
    def clear_abandoned_sessions(self, max_age_seconds: int = 86400) -> int:
        """Remove sessions that haven't been updated in the specified time."""
        pass
```

### Analytics and Metrics API (Optional)

Games may optionally implement these methods to support statistics and analytics:

```python
class GameAnalyticsInterface:
    def get_high_scores(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get high scores for the game."""
        pass
        
    def get_player_stats(self, player_id: str) -> Dict[str, Any]:
        """Get statistics for a specific player."""
        pass
        
    def get_concurrent_players(self) -> int:
        """Get the current number of active players."""
        pass
        
    def record_game_result(self, session_id: str, result: Dict[str, Any]) -> None:
        """Record the result of a completed game."""
        pass
        
    def get_game_metrics(self) -> Dict[str, Any]:
        """Get metrics about the game (plays, win rates, etc.)."""
        pass
```

### Standard Response Format

All API methods will return responses in a consistent format:

```python
{
    "status": str,  # "success", "error", or game-specific status
    "message": str,  # Optional human-readable message
    # Additional data specific to the method
}
```

Error responses will follow this format:

```python
{
    "status": "error",
    "message": str,  # Description of the error
    "error_code": str  # Optional error code for programmatic handling
}
```

## Session Lifecycle

The standard session lifecycle will be:

1. **Creation**: Player creates a new session via `create_session`
2. **Discovery**: Other players find the session via `get_open_sessions`
3. **Joining**: Players join via `join_session`
4. **Gameplay**: Players make moves via `add_player_move` and `process_move`
5. **Completion**: Game ends and results are recorded via `record_game_result`
6. **Cleanup**: Abandoned sessions are removed via `clear_abandoned_sessions`

## Session State Standard

All game sessions will maintain the following standard fields:

```python
{
    "id": str,  # Unique session identifier
    "status": str,  # "OPEN", "CLOSED", "IN_PROGRESS", "COMPLETED"
    "created_at": float,  # Unix timestamp
    "updated_at": float,  # Unix timestamp
    "players": List[str],  # List of player IDs
    "game_state": Dict[str, Any]  # Game-specific state information
}
```

## Consequences

### Positive

1. Standardized interfaces make it easier to develop new games
2. Server can uniformly manage all game sessions regardless of the specific game
3. Common operations like finding open games or joining sessions work consistently
4. Platform-wide features like statistics and analytics become possible
5. Abandoned sessions can be automatically cleaned up

### Negative

1. Existing games will need to be refactored to conform to the new API
2. May restrict some game-specific innovations that don't fit the standard API
3. Additional complexity for simple games that don't need all these features

### Mitigations

1. Provide base classes that implement common functionality, allowing games to inherit and override only what they need
2. Allow for extension methods specific to individual games
3. Phase in adoption, with existing games allowed a grace period before they must conform

## Implementation Notes

1. Create base classes for `GameInterface` and `GameDatabaseInterface` that games can inherit from
2. Implement a standard JSON-file based database adapter for games that don't need custom storage
3. Add server-side validation to ensure games properly implement the required interfaces
4. Develop testing tools to verify API compliance

## Alternatives Considered

1. **Microservices Approach**: Having each game as a separate service with its own API. Rejected due to increased deployment complexity.
2. **Event-Driven Architecture**: Using an event bus for game-server communication. Potentially useful for future expansion but adds complexity.
3. **Status Quo**: Letting each game define its own interface. Rejected due to maintenance and integration challenges.

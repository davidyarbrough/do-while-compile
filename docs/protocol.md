# doWhileCompile Client-Server Protocol

This document describes the communication protocol between clients and servers in the doWhileCompile framework. All messages are JSON-encoded and transmitted over a TCP socket connection.

## Connection Establishment

1. Clients connect to the server on the configured host and port (default: `0.0.0.0:7654`).
2. No handshake is required; clients can immediately begin sending requests after connection.

## Message Format

All messages (both requests and responses) follow a JSON format. Each message is sent as a complete JSON object in a single transmission.

### Request Format

```json
{
  "command": "command_name",
  "parameter1": "value1",
  "parameter2": "value2"
  // Additional parameters as required by the specific command
}
```

### Response Format

```json
{
  "status": "success|error|game_status",
  // Additional fields specific to the command and game state
}
```

## Standard Commands

### List Games

Request available games from the server.

#### Request

```json
{
  "command": "list_games"
}
```

#### Response

```json
{
  "status": "success",
  "games": [
    {
      "name": "game1-name",
      "description": "Description of game1",
      "tags": ["tag1", "tag2", "tag3"]
    },
    {
      "name": "game2-name",
      "description": "Description of game2",
      "tags": ["tag1", "tag4"]
    }
    // Additional games as available
  ]
}
```

### Start Game

Start a game session with the specified game.

#### Request

```json
{
  "command": "start_game",
  "game_name": "the-game"
}
```

#### Response

The response is the initial game state, which varies by game but typically includes:

```json
{
  "status": "started|lost|waiting|etc",
  "message": "A message describing the current game state",
  "options": {
    "A": "Action Description",
    "B": "Action Description"
    // Available options/moves for the player
  }
  // Additional game-specific state information
}
```

### Make Move

Submit a move or action to the current game.

#### Request

```json
{
  "command": "make_move",
  "move": "A"  // The player's chosen move, typically corresponds to an option key
}
```

#### Response

The response is the updated game state after the move:

```json
{
  "status": "updated|lost|won|waiting|error|etc",
  "message": "A message describing the result of the move",
  "options": {
    "A": "Action Description",
    "B": "Action Description"
    // Available options/moves for the player after this move
  }
  // Additional game-specific state information
}
```

### Get State

Request the current game state without making a move.

#### Request

```json
{
  "command": "get_state"
}
```

#### Response

Returns the current game state (same format as responses to `start_game` and `make_move`):

```json
{
  "status": "current_status",
  "message": "A message describing the current game state",
  "options": {
    // Available options/moves for the player
  }
  // Additional game-specific state information
}
```

### Download Game

Request the source code of a game. This allows clients to download and validate game files before playing.

#### Request

```json
{
  "command": "download_game",
  "game_name": "the-game"
}
```

#### Response

```json
{
  "status": "success",
  "game_name": "the-game",
  "file_name": "the_game.py",
  "content": "#!/usr/bin/env python3\n# Game source code..."
}
```

## Error Handling

When errors occur, the server responds with an error message:

```json
{
  "status": "error",
  "message": "Description of the error"
}
```

Common error scenarios include:
- Invalid request format: Missing required parameters or malformed JSON
- Unknown command: The command is not recognized by the server
- Game not found: The requested game does not exist on the server
- No game in progress: Attempting to make a move without starting a game
- Invalid move: The submitted move is not valid in the current game state

## Game State Format

Game states are game-specific, but generally include:

1. `status`: A string indicating the current status of the game (e.g., "started", "lost", "won", "waiting")
2. `message`: A user-friendly message describing the current state
3. `options`: A dictionary of available moves/actions the player can take
4. Additional game-specific fields as needed

Example game state for "the-game":

```json
{
  "status": "lost",
  "message": "You have played The Game. You lose. Sorry about that.",
  "options": {
    "Q": "Quit",
    "R": "Replay"
  }
}
```

## Security Considerations

1. **Game Validation**: Clients should validate downloaded game files against known hashes before execution. The doWhileCompile repository maintains a list of trusted games with verification hashes.

2. **Server Trust**: Clients should only connect to trusted servers, especially when downloading game files.

3. **Game Isolation**: The server isolates games from each other and from the server's internal operations. All game logic is encapsulated within the game implementation.

## Implementation Notes

- All strings are UTF-8 encoded
- Date and time values follow ISO 8601 format
- Numeric values are transmitted as JSON numbers
- Boolean values are transmitted as JSON booleans (`true` or `false`)
- Arrays are transmitted as JSON arrays
- Objects are transmitted as JSON objects

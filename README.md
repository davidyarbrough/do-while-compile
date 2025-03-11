# doWhileCompile

A client-server framework for terminal-based games that developers can play while waiting for their code to compile.

## Overview

doWhileCompile is designed to make those compilation wait times productive and fun. Built entirely in Python3, it provides a framework where developers can connect to servers and play quick, terminal-based games during downtime.

## Architecture

### Server
- Python3-based game server that hosts multiple games
- Manages game logic, state, and player connections
- Validates and processes client moves
- Provides real-time game updates to connected clients

### Client
- Python3-based terminal application
- Discovers servers on the local network or connects directly via IP
- Downloads game files (with security verification)
- Renders game state and accepts player input
- Optionally simulates moves locally when permitted by games

## Installation

### Requirements
- Python 3.x
- Network connectivity for multiplayer games

### Quick Install

```bash
# Server installation
./install_server.sh

# Client installation
./install_client.sh
```

## Usage

### Starting a Server

```bash
# From the server directory
python server.py [options]
```

### Connecting with a Client

```bash
# From the client directory
python client.py
```

The client will present options to:
1. Scan for servers on the local network
2. Connect directly to a server via IP and port
3. View and select from available games
4. Download game files (with security verification)

## Game Protocol

### Client-Server Communication
- Clients send moves to the server
- Server acknowledges all moves immediately
- Server sends game state updates to clients
- Clients wait for updates when it's not their turn

### Security
- Clients should only download games from trusted servers
- This repository maintains a list of trusted games with verification hashes
- All game logic runs on the server; clients handle display and input only

## Game Development

Games for doWhileCompile follow a standard interface that makes them compatible with both client and server applications. All games are developed following strict Test-Driven Development principles as outlined in the project's [constitution](./constitution.md).

### Adding a New Game
1. Create a new Python file in the `games` directory
2. Implement the required game interface
3. Write comprehensive tests for your game
4. Submit a pull request

## Project Structure

```
/
├── server/         # Server application code
├── client-nix/     # Client application code (Unix/Linux/MacOS)
├── games/          # Game implementations
├── docs/           # Documentation
├── bots/           # AI opponents (optional)
└── constitution.md # TDD Development rules
```

## Contributing

Contributions are welcome! Please make sure to:

1. Follow the Test-Driven Development workflow as outlined in the [constitution](./constitution.md)
2. Write tests before implementing features
3. Keep changes focused and purposeful
4. Document your code and your testing approach

## License

[License information here]

## Acknowledgments

- All contributors and testers
- The open-source community

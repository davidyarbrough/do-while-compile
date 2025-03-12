# Docker Setup for doWhileCompile

This document explains how to use Docker to run a doWhileCompile server with multiple clients for local multiplayer gaming.

## Prerequisites

- Docker installed on your system
- Docker Compose installed on your system
- Basic understanding of terminal/command line usage

## Docker Components

The Docker setup includes:

1. **Server Container**: Hosts the doWhileCompile game server with all games in the `/games` directory.
2. **Client Container**: On-demand client containers that can connect to the server.
3. **Shared Network**: All containers are on the same Docker network, allowing them to see each other.

## Getting Started

We've provided separate scripts to run the server and clients independently.

### Server Management

```bash
# Build and start the server with interactive dashboard
./run-server.sh --build

# Start the server in interactive mode (default)
./run-server.sh

# Start the server in detached mode (background)
./run-server.sh --detached

# Clean up orphaned containers when starting the server
./run-server.sh --remove-orphans

# View server logs (only needed in detached mode)
docker logs -f dwc-server

# Stop the server
docker compose down
```

#### Server Dashboard

By default, the server now starts in interactive mode with a dashboard that displays:

- Connected clients with automatically assigned guest names
- Server status and address information
- List of available games
- Real-time client activity

In the dashboard:
- Press `q` to quit the server
- Press `r` to refresh the display

### Client Management

```bash
# Build and start a client (will search for available servers)
./run-client.sh --build

# Start a client without rebuilding
./run-client.sh

# Connect to a specific server
./run-client.sh --host your-server-address --port 7654
```

When the client starts, you'll see an interactive command prompt. You can use the following commands:

- `connect` - Connect to the server (done automatically on startup)
- `list` - List available games
- `play` - Start a game
- `help` - Show all available commands
- `quit` - Exit the client

### Recommended Workflow

1. Start the server in one terminal:
   ```bash
   ./run-server.sh
   ```

2. Start clients in separate terminal windows:
   ```bash
   # Terminal 2
   ./run-client.sh
   
   # Terminal 3
   ./run-client.sh
   ```

3. When done, stop all containers:
   ```bash
   docker compose down
   ```

## How It Works

- The server container exposes port 7654, which is the default port for the doWhileCompile server.
- Each client container is generated on-demand when you run `run-client.sh`.
- The client script automatically searches for available servers on the Docker network and on localhost.
- All containers share the same Docker network, allowing them to discover each other.

## Server Discovery

The client script automatically:
1. Looks for a container named `dwc-server` on the Docker network
2. Checks if a server is available on localhost:7654
3. Provides options if no server is found

## Exiting Clients

When using a client container:
- Use Ctrl+D or type 'exit' to exit the client and stop the container

## Customization

To modify the Docker setup:

1. Edit `Dockerfile.server` to change the server configuration.
2. Edit `Dockerfile.client` to change the client configuration.
3. Edit `docker-compose.yml` to change the network configuration or base services.

## Troubleshooting

If you encounter issues:

1. Check server logs: `docker logs -f dwc-server`
2. Ensure the server is running: `docker ps | grep dwc-server`
3. Check that port 7654 is open: `nc -z localhost 7654`
4. Rebuild images if you've made code changes: `./run-server.sh --build` and `./run-client.sh --build`

#!/bin/bash
# Client launcher script for doWhileCompile

set -e

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Generate a unique client ID based on timestamp to avoid container name conflicts
CLIENT_ID="client-$(date +%s)"

echo -e "${GREEN}doWhileCompile Client Launcher${NC}"

# Build the client image if needed
if [ "$1" == "--build" ] || [ "$1" == "-b" ]; then
  echo -e "${YELLOW}Building Docker client image...${NC}"
  docker compose build client
  echo -e "${GREEN}Build completed!${NC}"
  shift
fi

# Build the client image if needed or requested
if [ "$1" == "--build" ] || [ "$1" == "-b" ] || ! docker image inspect "do-while-compile-client:latest" &>/dev/null; then
  echo -e "${YELLOW}Building client image...${NC}"
  docker compose build client
  echo -e "${GREEN}Build completed!${NC}"
  
  if [ "$1" == "--build" ] || [ "$1" == "-b" ]; then
    shift
  fi
fi

# Use the explicitly named image
CLIENT_IMAGE="do-while-compile-client:latest"

# Verify the image exists after build attempt
if ! docker image inspect "$CLIENT_IMAGE" &>/dev/null; then
  echo -e "${RED}Error: Could not find or build the client image.${NC}"
  echo -e "${RED}Please run 'docker compose build client' manually and check for errors.${NC}"
  exit 1
fi

echo -e "${GREEN}Using client image: $CLIENT_IMAGE${NC}"

# Check if server exists on the network
echo -e "${YELLOW}Looking for servers...${NC}"

# Use Docker's internal DNS to find the server
# In a real environment, this would scan the network more thoroughly
if docker ps | grep -q dwc-server; then
  echo -e "${GREEN}Found server at: dwc-server:7654${NC}"
  SERVER_FOUND=true
  SERVER_HOST="dwc-server"
  SERVER_PORT="7654"
else
  echo -e "${YELLOW}No server running on Docker network - checking localhost${NC}"
  
  # Check if we can connect to a server on localhost
  if nc -z localhost 7654 2>/dev/null; then
    echo -e "${GREEN}Found server at: localhost:7654${NC}"
    SERVER_FOUND=true
    SERVER_HOST="localhost"
    SERVER_PORT="7654"
  else
    echo -e "${RED}No server found on localhost:7654${NC}"
    SERVER_FOUND=false
  fi
fi

if [ "$SERVER_FOUND" == "false" ]; then
  echo -e "${YELLOW}Available options:${NC}"
  echo -e "1. Start a server with ./run-server.sh"
  echo -e "2. Specify a custom server with --host HOSTNAME --port PORT"
  
  if [ -z "$1" ]; then
    echo -e "${RED}No server found and no custom server specified. Exiting.${NC}"
    exit 1
  fi
fi

# Find all available Docker networks
echo -e "${YELLOW}Available networks:${NC}"
NETWORKS=$(docker network ls --format "{{.Name}}" | grep -v "none\|host\|bridge")
if [ -z "$NETWORKS" ]; then
  echo -e "${YELLOW}- default bridge network${NC}"
  NETWORK_OPT="--network bridge"
else
  for net in $NETWORKS; do
    echo -e "${YELLOW}- $net${NC}"
  done
  
  # Use the do-while-compile network by default
  if docker network ls --format "{{.Name}}" | grep -q "do-while-compile_game-net"; then
    NETWORK_OPT="--network do-while-compile_game-net"
    echo -e "${GREEN}Using do-while-compile_game-net network${NC}"
  else
    NETWORK_OPT="--network bridge"
    echo -e "${YELLOW}Using default bridge network${NC}"
  fi
fi

# Run the client container in interactive mode
echo -e "${YELLOW}Starting client container...${NC}"
echo -e "${GREEN}Use Ctrl+D or type 'exit' to exit the client.${NC}"

# Parse additional arguments for host/port
EXTRA_ARGS=""
while [[ $# -gt 0 ]]; do
  case $1 in
    --host)
      SERVER_HOST="$2"  # Override auto-detected host if specified
      shift 2
      ;;
    --port)
      SERVER_PORT="$2"  # Override auto-detected port if specified
      shift 2
      ;;
    *)
      EXTRA_ARGS="$EXTRA_ARGS $1"
      shift
      ;;
  esac
done

# Set the host and port for the client
if [ -n "$SERVER_HOST" ]; then
  EXTRA_ARGS="$EXTRA_ARGS --host $SERVER_HOST"
  echo -e "${GREEN}Connecting to server at $SERVER_HOST:${SERVER_PORT:-7654}${NC}"
fi

if [ -n "$SERVER_PORT" ]; then
  EXTRA_ARGS="$EXTRA_ARGS --port $SERVER_PORT"
fi

# Run client container with TTY so it works interactively
echo -e "${YELLOW}Starting client...${NC}"

docker run --rm -it \
  $NETWORK_OPT \
  --name "dwc-$CLIENT_ID" \
  "$CLIENT_IMAGE" \
  python -m client.src.cli $EXTRA_ARGS

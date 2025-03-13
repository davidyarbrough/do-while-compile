#!/bin/bash
# Server launcher script for doWhileCompile

set -e

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}doWhileCompile Server Launcher${NC}"

# Parse command line arguments
BUILD=false
DETACHED=false
REMOVE_ORPHANS=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --build|-b)
      BUILD=true
      shift
      ;;
    --detached|-d)
      DETACHED=true
      shift
      ;;
    --remove-orphans)
      REMOVE_ORPHANS=true
      shift
      ;;
    *)
      echo -e "${RED}Unknown option: $1${NC}"
      echo -e "Usage: $0 [--build] [--remove-orphans] [--detached]"
      exit 1
      ;;
  esac
done

# Stop any existing server instances
echo -e "${YELLOW}Stopping any existing server instances...${NC}"

# Find and remove any containers named dwc-server
if docker ps -a | grep -q dwc-server; then
  echo -e "${YELLOW}Found existing server container, forcibly removing...${NC}"
  docker rm -f dwc-server 2>/dev/null || true
fi

# Find and kill any containers running the server image
SERVER_CONTAINERS=$(docker ps -q --filter ancestor=do-while-compile-server:latest 2>/dev/null)
if [ -n "$SERVER_CONTAINERS" ]; then
  echo -e "${YELLOW}Found additional server containers, forcibly removing...${NC}"
  docker rm -f $SERVER_CONTAINERS 2>/dev/null || true
fi

# Clean up orphaned client containers if requested
if $REMOVE_ORPHANS; then
  echo -e "${YELLOW}Cleaning up orphaned client containers...${NC}"
  ORPHANED_CLIENTS=$(docker ps -a --format "{{.Names}}" | grep dwc-client 2>/dev/null)
  if [ -n "$ORPHANED_CLIENTS" ]; then
    docker rm -f $ORPHANED_CLIENTS 2>/dev/null || true
    echo -e "${GREEN}Removed orphaned client containers.${NC}"
  fi
fi

# Wait a moment to ensure all containers are fully stopped
sleep 1

# Build the server image if needed or requested
if $BUILD || ! docker image inspect "do-while-compile-server:latest" &>/dev/null; then
  echo -e "${YELLOW}Building server image...${NC}"
  docker build -t do-while-compile-server:latest -f Dockerfile.server .
  echo -e "${GREEN}Build completed!${NC}"
fi

# Manage Docker network
echo -e "${YELLOW}Setting up Docker network...${NC}"
NETWORK_NAME="do-while-compile_game-net"

# Check if network exists
if docker network inspect $NETWORK_NAME &>/dev/null; then
  echo -e "${GREEN}Using existing network: $NETWORK_NAME${NC}"
else
  # Create the network if it doesn't exist
  docker network create $NETWORK_NAME
  echo -e "${GREEN}Network created successfully.${NC}"
fi

# Check if we should run in detached mode
if $DETACHED; then
  echo -e "${YELLOW}Starting server in detached mode...${NC}"
  docker run -d --rm \
    --name dwc-server \
    --network $NETWORK_NAME \
    -p 7654:7654 \
    -v "$(pwd)/games:/app/games" \
    -v "$(pwd)/server/src:/app/server/src" \
    do-while-compile-server:latest
  
  echo -e "${GREEN}Server started at localhost:7654${NC}"
  echo -e "\nTo view server logs, run:"
  echo -e "${YELLOW}   docker logs -f dwc-server${NC}"
  echo -e "\nTo stop the server, run:"
  echo -e "${YELLOW}   docker stop dwc-server${NC}"
  exit 0
fi

# Start the server in interactive mode with dashboard
echo -e "${YELLOW}Starting server in interactive mode with dashboard...${NC}"
echo -e "${YELLOW}Press Ctrl+C to quit server${NC}"

# Run the server directly with Docker
docker run --rm -it \
  --name dwc-server \
  --network $NETWORK_NAME \
  -p 7654:7654 \
  -v "$(pwd)/games:/app/games" \
  -v "$(pwd)/server/src:/app/server/src" \
  do-while-compile-server:latest \
  python -m server.src.server --interactive

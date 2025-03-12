#!/bin/bash
# Docker management script for doWhileCompile

set -e

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}doWhileCompile Docker Environment Management${NC}"

function build_images() {
  echo -e "${YELLOW}Building Docker images...${NC}"
  docker compose build
  echo -e "${GREEN}Build completed!${NC}"
}

function start_server() {
  echo -e "${YELLOW}Starting server in detached mode...${NC}"
  docker compose up -d server
  echo -e "${GREEN}Server started at localhost:7654${NC}"
}

function start_all() {
  echo -e "${YELLOW}Starting server and all clients in detached mode...${NC}"
  docker compose up -d
  echo -e "${GREEN}All containers started!${NC}"
  echo -e "\nTo attach to clients, use:"
  echo -e "${YELLOW}   ./docker-run.sh client1${NC}"
  echo -e "${YELLOW}   ./docker-run.sh client2${NC}"
  echo -e "${YELLOW}   ./docker-run.sh client3${NC}"
}

function attach_to_client() {
  client_id=$1
  if [[ -z $client_id ]]; then
    echo -e "${RED}Error: Please specify a client (client1, client2, or client3)${NC}"
    exit 1
  fi
  
  echo -e "${YELLOW}Attaching to $client_id...${NC}"
  echo -e "${YELLOW}Use Ctrl+P followed by Ctrl+Q to detach without stopping the container${NC}"
  docker attach dwc-$client_id
}

function stop_all() {
  echo -e "${YELLOW}Stopping all containers...${NC}"
  docker compose down
  echo -e "${GREEN}All containers stopped!${NC}"
}

function show_logs() {
  container=$1
  if [[ -z $container ]]; then
    echo -e "${RED}Error: Please specify a container (server, client1, client2, or client3)${NC}"
    exit 1
  fi
  
  echo -e "${YELLOW}Showing logs for dwc-$container...${NC}"
  docker logs -f dwc-$container
}

function show_usage() {
  echo "Usage: $0 [command]"
  echo ""
  echo "Commands:"
  echo "  build       - Build Docker images"
  echo "  start       - Start the server only"
  echo "  up          - Start server and all clients"
  echo "  client1     - Attach to client1 container"
  echo "  client2     - Attach to client2 container"
  echo "  client3     - Attach to client3 container"
  echo "  logs [container] - Show logs for a container (server, client1, client2, client3)"
  echo "  down        - Stop all containers"
  echo "  help        - Show this help message"
  echo ""
}

case "$1" in
  build)
    build_images
    ;;
  start)
    start_server
    ;;
  up)
    start_all
    ;;
  client1|client2|client3)
    attach_to_client $1
    ;;
  logs)
    show_logs $2
    ;;
  down)
    stop_all
    ;;
  help|--help|-h)
    show_usage
    ;;
  *)
    show_usage
    ;;
esac

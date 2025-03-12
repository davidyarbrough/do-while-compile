#!/bin/bash
# Server launcher script for doWhileCompile

set -e

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}doWhileCompile Server Launcher${NC}"

# Build the server image if needed or requested
if [ "$1" == "--build" ] || [ "$1" == "-b" ] || ! docker image inspect "do-while-compile-server:latest" &>/dev/null; then
  echo -e "${YELLOW}Building server image...${NC}"
  docker compose build server
  echo -e "${GREEN}Build completed!${NC}"
  
  if [ "$1" == "--build" ] || [ "$1" == "-b" ]; then
    shift
  fi
fi

# Stop any existing server
echo -e "${YELLOW}Stopping any existing server...${NC}"
docker compose down server 2>/dev/null || true

# Start the server
echo -e "${YELLOW}Starting server in detached mode...${NC}"
docker compose up -d server

echo -e "${GREEN}Server started at localhost:7654${NC}"
echo -e "\nTo view server logs, run:"
echo -e "${YELLOW}   docker logs -f dwc-server${NC}"
echo -e "\nTo stop the server, run:"
echo -e "${YELLOW}   docker compose down${NC}"

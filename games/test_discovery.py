#!/usr/bin/env python3
"""
Test script for game discovery

This script tests that the game discovery mechanism works correctly
and can find all available game implementations.
"""

import sys
from pprint import pprint

# Import the games package to trigger discovery
import games

def main():
    """Main test function"""
    print("Discovered games:")
    print("----------------")
    
    # Print all discovered games
    for game_name, game_class in games.available_games.items():
        game_instance = game_class()
        print(f"* {game_name}: {game_instance.description}")
        print(f"  Tags: {', '.join(game_instance.tags)}")
        print()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

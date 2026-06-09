"""
Test script for game-compatible keyboard input.
This will send keys using pydirectinput to verify Shadow Fight can receive them.
"""

import time
from game_input import send_direction, send_combat

print("=" * 50)
print("GAME INPUT TEST - pydirectinput")
print("=" * 50)
print()
print("This will test if keys can reach Shadow Fight.")
print()
print("INSTRUCTIONS:")
print("1. Open Shadow Fight (or any text editor like Notepad)")
print("2. Click inside the game/notepad window to make it active")
print("3. Press ENTER here to start the test")
print()
input("Press ENTER when ready...")

print()
print("=" * 50)
print("Starting test in 3 seconds...")
print("=" * 50)
time.sleep(3)

# Test direction keys
print("\n[TEST 1] Testing DIRECTION keys (WASD)...")
print("You should see the character move or see W/A/S/D in notepad")
print()

directions = ['RIGHT', 'LEFT', 'UP', 'DOWN']
for direction in directions:
    print(f"  Sending: {direction}...")
    send_direction(direction)
    time.sleep(0.8)

print()
print("[TEST 2] Testing DIAGONAL directions...")
print()

diagonals = ['UP_RIGHT', 'UP_LEFT', 'DOWN_RIGHT', 'DOWN_LEFT']
for direction in diagonals:
    print(f"  Sending: {direction}...")
    send_direction(direction)
    time.sleep(0.8)

# Test combat keys
print()
print("[TEST 3] Testing COMBAT keys (K, L)...")
print("You should see punch/kick or K/L in notepad")
print()

combat = ['PUNCH', 'KICK', 'PUNCH', 'KICK']
for action in combat:
    print(f"  Sending: {action}...")
    send_combat(action)
    time.sleep(0.5)

print()
print("=" * 50)
print("TEST COMPLETE!")
print("=" * 50)
print()
print("RESULTS:")
print("- If you saw movement in Shadow Fight → SUCCESS! ✓")
print("- If you saw W/A/S/D/K/L in notepad → Keys are working ✓")
print("- If nothing happened → Game might be in fullscreen (try windowed mode)")
print()
print("If keys are working in notepad but NOT in Shadow Fight:")
print("1. Make sure Shadow Fight is in WINDOWED mode (not fullscreen)")
print("2. Click inside the game window before testing")
print("3. Check game settings for key bindings")

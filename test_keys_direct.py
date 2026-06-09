"""
Direct keyboard test for Shadow Fight
This will help verify if pyautogui can send keys to the game
"""

import pyautogui
import time

print("=" * 60)
print("DIRECT KEYBOARD TEST FOR SHADOW FIGHT")
print("=" * 60)
print()
print("This will test if keys can reach Shadow Fight game.")
print()
print("INSTRUCTIONS:")
print("1. Click on Shadow Fight window NOW")
print("2. Wait 5 seconds")
print("3. Watch your character - it should move and attack")
print()

input("Press ENTER when Shadow Fight is active (clicked)...")

print("\nStarting test in 3 seconds...")
print("Make sure Shadow Fight is clicked!")
time.sleep(3)

print("\n--- Testing Movement Keys ---")
print("Sending 'd' key (move forward)...")
for i in range(5):
    pyautogui.press('d')
    print(f"  Tap {i+1}: 'd' key sent")
    time.sleep(0.5)

time.sleep(1)

print("\nSending 'w' key (jump)...")
for i in range(3):
    pyautogui.press('w')
    print(f"  Tap {i+1}: 'w' key sent")
    time.sleep(0.5)

time.sleep(1)

print("\n--- Testing Combat Keys ---")
print("Sending 'k' key (punch)...")
for i in range(5):
    pyautogui.press('k')
    print(f"  Tap {i+1}: 'k' key sent")
    time.sleep(0.3)

time.sleep(1)

print("\nSending 'l' key (kick)...")
for i in range(5):
    pyautogui.press('l')
    print(f"  Tap {i+1}: 'l' key sent")
    time.sleep(0.3)

print("\n" + "=" * 60)
print("TEST COMPLETE!")
print("=" * 60)
print()
print("RESULTS:")
print("  Did the character move forward? (d key)")
print("  Did the character jump? (w key)")
print("  Did the character punch? (k key)")
print("  Did the character kick? (l key)")
print()
print("If YES: pyautogui works! main.py should work too.")
print("If NO: Shadow Fight may not accept keyboard input.")
print()
print("TRY THIS:")
print("  1. Manually press W, A, S, D, K, L on your keyboard")
print("  2. If manual keys work but this test fails:")
print("     - Shadow Fight may block automation")
print("     - Try running as Administrator")
print()

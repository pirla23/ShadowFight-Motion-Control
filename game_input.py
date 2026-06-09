# ==========================================
# GAME INPUT MODULE
# Uses pydirectinput for game-compatible keyboard input
# ==========================================

try:
    import pydirectinput
    print("✓ Using pydirectinput (game-compatible)")
    USE_DIRECTINPUT = True
except ImportError:
    import pyautogui as pydirectinput
    print("⚠ pydirectinput not found, using pyautogui fallback")
    print("  Install pydirectinput for better game compatibility:")
    print("  pip install pydirectinput")
    USE_DIRECTINPUT = False

# Configure input speed
pydirectinput.PAUSE = 0.01

def press_key(key):
    """
    Press and release a key using game-compatible input.
    Works with most games including Shadow Fight.
    """
    try:
        pydirectinput.press(key)
    except Exception as e:
        print(f"⚠ Key press error: {e}")

def press_keys(keys):
    """
    Press multiple keys simultaneously (for diagonals).
    """
    try:
        for key in keys:
            pydirectinput.press(key)
    except Exception as e:
        print(f"⚠ Multi-key press error: {e}")

# Key mapping for Shadow Fight
DIRECTION_KEYS = {
    'RIGHT': ['d'],
    'LEFT': ['a'],
    'UP': ['w'],
    'DOWN': ['s'],
    'UP_RIGHT': ['w', 'd'],
    'UP_LEFT': ['w', 'a'],
    'DOWN_RIGHT': ['s', 'd'],
    'DOWN_LEFT': ['s', 'a']
}

COMBAT_KEYS = {
    'PUNCH': 'k',
    'KICK': 'l',
    'COMBO': 'c'
}

def send_direction(direction):
    """Send direction key(s) to game."""
    if direction in DIRECTION_KEYS:
        keys = DIRECTION_KEYS[direction]
        press_keys(keys)
        return True
    return False

def send_combat(action):
    """Send combat key to game."""
    if action in COMBAT_KEYS:
        press_key(COMBAT_KEYS[action])
        return True
    return False

def send_directional_attack(direction, action):
    """
    Send direction + combat keys together for directional attacks.
    This creates different attack styles in games like Shadow Fight.
    
    Example: UP_RIGHT + PUNCH = w+d+k (jump forward punch special move)
    """
    keys_sent = []
    
    # Send direction keys first
    if direction in DIRECTION_KEYS:
        direction_keys = DIRECTION_KEYS[direction]
        for key in direction_keys:
            press_key(key)
        keys_sent.extend(direction_keys)  # Add to list AFTER loop (not inside)
    
    # Then send combat key
    if action in COMBAT_KEYS:
        combat_key = COMBAT_KEYS[action]
        press_key(combat_key)
        keys_sent.append(combat_key)
    
    return keys_sent if keys_sent else None

# Directional Attacks & Performance Update

## ✅ Changes Made

### 1. **Directional Attacks** (NEW FEATURE!)
Now when you punch or kick while moving, you get **different attack styles**:

**Examples:**
- **Standing punch** = Just 'K' key
- **Forward punch** = 'D' + 'K' keys (different attack animation)
- **Jump punch** = 'W' + 'K' keys (aerial attack)
- **Crouch kick** = 'S' + 'L' keys (low kick)
- **Forward jump punch** = 'W' + 'D' + 'K' keys (diving attack)

This makes the combat system **much more versatile** - same gestures, different moves based on position!

### 2. **Faster Direction Response**
- **OLD**: Direction keys tap every 1.0 second
- **NEW**: Direction keys tap every **0.5 second** (2x faster)

This makes movement much more responsive and fluid during gameplay.

---

## 🎮 How It Works

### Attack System Logic:

```
IF joystick is CENTER:
    PUNCH gesture → Send 'K' only (standing punch)
    KICK gesture → Send 'L' only (standing kick)

IF joystick is in ANY direction (RIGHT, LEFT, UP, DOWN, diagonals):
    PUNCH gesture → Send direction keys + 'K' (directional punch)
    KICK gesture → Send direction keys + 'L' (directional kick)
```

### Direction + Attack Combinations:

| Joystick Direction | Gesture | Keys Sent | Attack Style |
|-------------------|---------|-----------|--------------|
| CENTER | PUNCH | K | Standing punch |
| CENTER | KICK | L | Standing kick |
| RIGHT | PUNCH | D + K | Forward punch |
| RIGHT | KICK | D + L | Forward kick |
| LEFT | PUNCH | A + K | Backward punch |
| UP | PUNCH | W + K | Jump punch |
| DOWN | KICK | S + L | Crouch kick |
| UP_RIGHT | PUNCH | W + D + K | Diagonal jump attack |
| DOWN_LEFT | KICK | S + A + L | Diagonal crouch kick |

All 8 directions × 2 attacks = **16 different attack styles** from just 2 gestures!

---

## 🔧 Technical Changes

### Files Modified:

**1. game_input.py** (NEW FUNCTION)
```python
def send_directional_attack(direction, action):
    """
    Send direction + combat keys together for directional attacks.
    """
    # Sends direction keys first, then combat key
    # Example: RIGHT + PUNCH → sends 'd', then 'k'
```

**2. engine.py** (UPDATED)
```python
def resolve_inputs(stream, current_time, combo_locked, current_direction="CENTER"):
    """
    Now accepts current_direction parameter.
    If direction is not CENTER, sends directional attack.
    """
```

**3. main.py** (UPDATED)
```python
# Pass stable_direction to engine
action_executed, engine.combo_lock_until, executed_combo = engine.resolve_inputs(
    input_stream,
    current_time,
    current_time < engine.combo_lock_until,
    stable_direction  # <-- NEW: Pass joystick direction
)

# Faster direction cooldown
DIRECTION_COOLDOWN = 0.5  # Changed from 1.0 to 0.5 seconds
```

---

## 📊 Performance Comparison

### Before:
- Standing punch/kick only
- Direction keys every 1.0 second
- Limited combat variety

### After:
- **16 different attack combinations**
- Direction keys every **0.5 second** (2x faster)
- Much more dynamic combat

---

## 🎯 User Experience Improvements

### Combat Variety:
- **Before**: Only 2 moves (punch/kick)
- **After**: 16+ different attacks depending on position

### Movement Speed:
- **Before**: 1 second delay between direction inputs (felt sluggish)
- **After**: 0.5 second delay (feels responsive and smooth)

### Gameplay Flow:
- **Before**: Move → Wait → Attack
- **After**: Move + Attack simultaneously for fluid combos

---

## 🧪 Testing

### Test Directional Attacks:
1. Run: `python main.py`
2. Calibrate with 'C' key
3. Try these combinations:
   - Move joystick RIGHT → Make FIST → Should see "RIGHT PUNCH → Keys: ['d', 'k']"
   - Move joystick UP → Open PALM → Should see "UP KICK → Keys: ['w', 'l']"
   - Keep joystick CENTER → Make FIST → Should see "PUNCH (K)"

### Expected Terminal Output:
```
→ DIRECTION TAP: RIGHT → Keys: ['d']
→ INPUT: PUNCH
✓ RIGHT PUNCH → Keys: ['d', 'k']

→ DIRECTION TAP: UP → Keys: ['w']
→ INPUT: KICK
✓ UP KICK → Keys: ['w', 'l']

→ INPUT: PUNCH
✓ PUNCH (K)
```

---

## 🎮 How to Play with Directional Attacks

### Basic Combos:
1. **Advancing Attack**: Hold RIGHT → PUNCH → Forward strike
2. **Jumping Strike**: Hold UP → PUNCH → Aerial attack
3. **Sweep Kick**: Hold DOWN → KICK → Low attack
4. **Retreat Attack**: Hold LEFT → KICK → Defensive kick

### Advanced Combos:
1. **Dive Attack**: Hold UP_RIGHT → PUNCH → Diagonal jump strike
2. **Sliding Kick**: Hold DOWN_RIGHT → KICK → Moving low kick
3. **Quick Combo**: RIGHT → PUNCH → release → PUNCH (forward then standing)

---

## ⚙️ Configuration

If you want to adjust cooldown times, edit these values in `main.py`:

```python
# Direction movement cooldown
DIRECTION_COOLDOWN = 0.5  # Current: 0.5 seconds (fast)

# Combat cooldowns
PUNCH_COOLDOWN = 0.50  # Punch cooldown
KICK_COOLDOWN = 0.50   # Kick cooldown
```

**Recommended settings:**
- DIRECTION_COOLDOWN: **0.5** (responsive movement)
- PUNCH_COOLDOWN: **0.50** (prevents spam)
- KICK_COOLDOWN: **0.50** (prevents spam)

---

## ✅ Benefits Summary

1. ✅ **16+ attack variations** from 2 gestures
2. ✅ **2x faster movement** response (0.5s vs 1.0s)
3. ✅ **Fluid combat** - move and attack simultaneously
4. ✅ **Better game feel** - more responsive and dynamic
5. ✅ **Professional gameplay** - matches how real fighting games work

---

## 🚀 Ready to Play!

```bash
# Run the updated version
python main.py
```

Now you can:
- Move smoothly with 0.5s response
- Execute 16 different attacks
- Play Shadow Fight with full combat variety!

Enjoy the improved gameplay! 🎮🥋

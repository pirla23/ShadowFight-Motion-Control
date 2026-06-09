import cv2
import mediapipe as mp
import math
from collections import deque, Counter
import time
import engine
from game_input import send_direction

# Disable pyautogui failsafe (not used anymore, but imported by engine)
try:
    import pyautogui
    pyautogui.FAILSAFE = False
except:
    pass

# ==========================================
# MEDIAPIPE SETUP
# ==========================================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.3,  # Lower = better detection when moving fast
    min_tracking_confidence=0.3,   # Lower = tracks better during fast movement
    model_complexity=1             # Better tracking quality
)

# ==========================================
# CAMERA
# ==========================================
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera not found!")
    exit()

# ==========================================
# JOYSTICK SETTINGS
# ==========================================
center_x = None
center_y = None

direction_buffer = deque(maxlen=2)  # Reduced from 3 to 2 for faster response

DEAD_ZONE = 30  # Reduced from 40 to 30 pixels for better sensitivity

# ==========================================
# DIRECTION FUNCTION
# ==========================================
def get_direction(dx, dy):

    distance = math.sqrt(dx * dx + dy * dy)

    if distance < DEAD_ZONE:
        return "CENTER"

    angle = math.degrees(math.atan2(-dy, dx))

    if angle < 0:
        angle += 360

    if angle >= 337.5 or angle < 22.5:
        return "RIGHT"

    elif angle < 67.5:
        return "UP_RIGHT"

    elif angle < 112.5:
        return "UP"

    elif angle < 157.5:
        return "UP_LEFT"

    elif angle < 202.5:
        return "LEFT"

    elif angle < 247.5:
        return "DOWN_LEFT"

    elif angle < 292.5:
        return "DOWN"

    else:
        return "DOWN_RIGHT"

# ==========================================
# RIGHT HAND ACTION DETECTION
# ==========================================
def detect_right_hand_action(lm):
    
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    
    folded = []
    
    for t, p in zip(tips, pips):
        folded.append(lm[t].y > lm[p].y)
    
    # STRICT FIST (PUNCH)
    is_fist = all(folded)
    
    # OPEN PALM (KICK)
    is_open = not any(folded)
    
    if is_fist:
        return "PUNCH"
    
    if is_open:
        return "KICK"
    
    return None

# ==========================================
# MAIN LOOP
# ==========================================
print("===================================")
print("Virtual Finger Joystick - ROBUST ENGINE")
print("Press C = Set Center (10-frame average)")
print("Press Q = Quit")
print("===================================")
print("")
print("IMPORTANT:")
print("1. Position this window to the SIDE (don't cover game)")
print("2. Click on Notepad or Shadow Fight to make it ACTIVE")
print("3. Keep that window active while using hand gestures")
print("4. Keys will be sent to the active window")
print("")
input("Press ENTER when ready to start...")

# ==========================================
# PHASE 3.3: INPUT STREAM ENGINE (SINGLE SOURCE OF TRUTH)
# ==========================================

# INPUT STREAM - Only source of truth for combat inputs
input_stream = deque(maxlen=20)  # Stores raw input events only

# Gesture buffer for detection stability (keep this - it's for detection, not storage)
gesture_buffer = deque(maxlen=5)

# Intent system - converts stable gestures to actionable intents
current_intent = "NONE"
intent_timestamp = 0.0
INTENT_TIMEOUT = 0.5

# Gesture stability tracking
gesture_stable_time = 0.0
GESTURE_STABILITY_THRESHOLD = 0.15  # 150ms

# Combat cooldowns (prevent spam)
PUNCH_COOLDOWN = 0.20
KICK_COOLDOWN = 0.20
last_punch_time = 0.0
last_kick_time = 0.0

# Combo system
COMBO_LOCK_DURATION = 0.6  # Combo lock window

# Hand tracking
right_hand_found = False

# ==========================================
# CALIBRATION SYSTEM (10-FRAME AVERAGE)
# ==========================================
calibration_buffer_x = deque(maxlen=10)
calibration_buffer_y = deque(maxlen=10)
calibration_mode = False

# FPS tracking
fps = 0
fps_counter = 0
fps_time = time.time()

# Game control logging
log_file = open("game_control_log.txt", "w", buffering=1)  # Line buffered
log_file.write("=== Shadow Fight Game Control Log ===\n")
log_file.write("Timestamp | Left Hand Direction | Right Hand Action\n")
log_file.write("="*60 + "\n")

# Track last logged state to avoid spam
last_logged_direction = "CENTER"
last_logged_action = "NONE"

# Track last sent direction for keyboard control
last_sent_direction = "CENTER"
direction_keys_pressed = []  # Track which keys are currently held down

# Direction key cooldown system (like punch/kick)
DIRECTION_COOLDOWN = 0.5  # 0.5 second between direction key taps for fast response
last_direction_time = 0.0

# Double-tap detection system for intentional movements
direction_tap_history = deque(maxlen=4)  # Store last 4 direction changes
DOUBLE_TAP_WINDOW = 0.4  # 400ms window for double-tap detection
last_double_tap_time = 0.0
DOUBLE_TAP_COOLDOWN = 0.8  # Prevent double-tap spam

while True:

    success, img = cap.read()

    if not success:
        continue

    img = cv2.flip(img, 1)

    h, w, _ = img.shape

    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    # FPS calculation
    fps_counter += 1
    current_time = time.time()
    if current_time - fps_time >= 1.0:
        fps = fps_counter
        fps_counter = 0
        fps_time = current_time

    stable_direction = "CENTER"

    current_tip_x = None
    current_tip_y = None
    
    # Detect gesture this frame (raw detection)
    detected_gesture = "NONE"

    if results.multi_hand_landmarks and results.multi_handedness:

        right_hand_found = False

        for hand_landmarks, hand_info in zip(
            results.multi_hand_landmarks,
            results.multi_handedness
        ):

            hand_label = hand_info.classification[0].label

            mp_draw.draw_landmarks(
                img,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            wrist = hand_landmarks.landmark[0]

            wx = int(wrist.x * w)
            wy = int(wrist.y * h)

            cv2.putText(
                img,
                hand_label,
                (wx - 30, wy - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            # ==================================
            # LEFT HAND JOYSTICK
            # ==================================
            if hand_label == "Left":

                tip = hand_landmarks.landmark[8]

                current_tip_x = int(tip.x * w)
                current_tip_y = int(tip.y * h)

                cv2.circle(
                    img,
                    (current_tip_x, current_tip_y),
                    10,
                    (0, 255, 255),
                    -1
                )

                if center_x is not None:

                    dx = current_tip_x - center_x
                    dy = current_tip_y - center_y

                    raw_direction = get_direction(dx, dy)

                    # Fast response: Use direct detection for movements outside dead zone
                    # Only buffer CENTER positions to prevent jitter near dead zone
                    distance = math.sqrt(dx * dx + dy * dy)
                    
                    if distance > DEAD_ZONE * 1.5:  # Clear movement - respond immediately
                        stable_direction = raw_direction
                        direction_buffer.clear()  # Clear buffer for instant response
                    else:
                        # Near dead zone - use 2-frame buffer to reduce jitter
                        direction_buffer.append(raw_direction)
                        if len(direction_buffer) >= 2:
                            stable_direction = Counter(direction_buffer).most_common(1)[0][0]
                        else:
                            stable_direction = raw_direction

                    cv2.line(
                        img,
                        (center_x, center_y),
                        (current_tip_x, current_tip_y),
                        (255, 0, 0),
                        2
                    )

            # ==================================
            # RIGHT HAND ACTION
            # ==================================
            if hand_label == "Right":
                
                right_hand_found = True
                
                action = detect_right_hand_action(hand_landmarks.landmark)
                
                if action is not None:
                    detected_gesture = action

    # ==========================================
    # HAND LOSS HANDLING
    # ==========================================
    if not right_hand_found:
        detected_gesture = "NONE"
        gesture_buffer.clear()
        current_intent = "NONE"

    # ==========================================
    # GESTURE BUFFER SYSTEM (5-FRAME MAJORITY VOTE)
    # ==========================================
    gesture_buffer.append(detected_gesture)
    
    # Determine current gesture from buffer (majority vote)
    current_gesture = "NONE"
    
    if len(gesture_buffer) >= 3:
        vote_result = Counter(gesture_buffer).most_common(1)[0]
        buffer_gesture = vote_result[0]
        vote_count = vote_result[1]
        
        # Accept gesture if 3+ votes
        if vote_count >= 3:
            current_gesture = buffer_gesture

    # ==========================================
    # INTENT GENERATION (CONVERTS GESTURE TO INTENT)
    # ==========================================
    # Only create intent when gesture is stable for threshold time
    if current_gesture != "NONE":
        # Check if this gesture has been stable long enough
        time_held = current_time - gesture_stable_time
        
        if time_held >= GESTURE_STABILITY_THRESHOLD:
            # Gesture is stable - create intent if needed
            if current_intent != current_gesture:
                current_intent = current_gesture
                intent_timestamp = current_time
                print(f"→ INTENT: {current_intent}")
    else:
        # No gesture - reset stability timer
        gesture_stable_time = current_time
    
    # Clear expired intents
    if current_intent != "NONE":
        if current_time - intent_timestamp > INTENT_TIMEOUT:
            current_intent = "NONE"

    # ==========================================
    # INTENT TO INPUT STREAM (INSERT, DON'T EXECUTE)
    # ==========================================
    # Intent inserts events into stream - engine handles execution
    pending_input = None
    
    if current_intent == "PUNCH":
        if current_time - last_punch_time > PUNCH_COOLDOWN:
            pending_input = 'PUNCH'
            last_punch_time = current_time
    
    elif current_intent == "KICK":
        if current_time - last_kick_time > KICK_COOLDOWN:
            pending_input = 'KICK'
            last_kick_time = current_time
    
    # Insert pending input into stream (if any)
    if pending_input:
        input_stream.append({
            'type': pending_input,
            'timestamp': current_time,
            'consumed': False
        })
        print(f"→ INPUT: {pending_input}")

    # ==========================================
    # INPUT RESOLUTION ENGINE (SINGLE EXECUTION PATH)
    # ==========================================
    
    # Call resolution engine once per frame with current direction for directional attacks
    action_executed, engine.combo_lock_until, executed_combo = engine.resolve_inputs(
        input_stream,
        current_time,
        current_time < engine.combo_lock_until,
        stable_direction  # Pass current joystick direction for directional attacks
    )
    
    # Update last combo name if combo was executed
    if executed_combo:
        engine.last_combo_name = executed_combo
    
    # ==========================================
    # LOG TO FILE FOR GAME CONTROL
    # ==========================================
    # Log when direction or action changes
    if stable_direction != last_logged_direction or current_intent != last_logged_action:
        timestamp_str = time.strftime("%H:%M:%S", time.localtime(current_time))
        log_entry = f"{timestamp_str} | {stable_direction:15s} | {current_intent}\n"
        log_file.write(log_entry)
        
        last_logged_direction = stable_direction
        last_logged_action = current_intent
    
    # ==========================================
    # DOUBLE-TAP DETECTION FOR INTENTIONAL MOVES
    # ==========================================
    # Track direction changes to detect: CENTER→RIGHT→CENTER→RIGHT = dash forward
    # This prevents accidental movements while allowing intentional double-taps
    
    # Record direction changes in history
    if stable_direction != last_logged_direction:
        direction_tap_history.append({
            'direction': stable_direction,
            'timestamp': current_time
        })
    
    # Check for double-tap patterns (CENTER→DIR→CENTER→DIR)
    detected_double_tap = None
    if len(direction_tap_history) >= 4 and (current_time - last_double_tap_time) > DOUBLE_TAP_COOLDOWN:
        # Get last 4 direction changes
        recent_taps = list(direction_tap_history)[-4:]
        
        # Check timing - all within double-tap window?
        time_span = recent_taps[-1]['timestamp'] - recent_taps[0]['timestamp']
        
        if time_span <= DOUBLE_TAP_WINDOW:
            # Check pattern: CENTER → DIR → CENTER → DIR
            if (recent_taps[0]['direction'] == 'CENTER' and
                recent_taps[1]['direction'] == recent_taps[3]['direction'] and
                recent_taps[2]['direction'] == 'CENTER' and
                recent_taps[1]['direction'] != 'CENTER'):
                
                detected_double_tap = recent_taps[1]['direction']
                last_double_tap_time = current_time
                
                print(f"⚡ DOUBLE-TAP: {detected_double_tap} (intentional movement)")
    
    # ==========================================
    # SEND KEYBOARD KEYS FOR JOYSTICK DIRECTION
    # ==========================================
    # SMART DIRECTION SYSTEM:
    # - Simple directions (UP/DOWN/LEFT/RIGHT) = Movement keys ONLY
    # - Diagonal directions = Saved for special moves (when combined with attack)
    # - Double-tap detected = Send double-tap for dash/jump
    
    if detected_double_tap:
        # Send double-tap (e.g., dash forward, double jump)
        if send_direction(detected_double_tap):
            print(f"→ DASH: {detected_double_tap}")
    
    elif stable_direction != "CENTER":
        # Check if cooldown period has passed
        if current_time - last_direction_time >= DIRECTION_COOLDOWN:
            # ONLY send simple directions for movement
            # Diagonal directions are reserved for special moves (with attacks)
            simple_directions = ["UP", "DOWN", "LEFT", "RIGHT"]
            
            if stable_direction in simple_directions:
                # Send direction using game-compatible input
                if send_direction(stable_direction):
                    # Update last direction time
                    last_direction_time = current_time
                    
                    # Update display list for HUD
                    direction_key_map = {
                        "UP": ['w'],
                        "DOWN": ['s'],
                        "LEFT": ['a'],
                        "RIGHT": ['d']
                    }
                    direction_keys_pressed = direction_key_map.get(stable_direction, [])
                    
                    print(f"→ MOVE: {stable_direction} → Keys: {direction_keys_pressed}")
            else:
                # Diagonal direction - don't send yet, wait for attack
                # This prevents accidental diagonal movements
                # Diagonals are only used for special moves (with punch/kick)
                direction_keys_pressed = []
                print(f"→ HOLD DIAGONAL: {stable_direction} (waiting for attack)")
    else:
        # In center - clear display
        direction_keys_pressed = []

    # ==========================================
    # DRAW CENTER
    # ==========================================
    if center_x is not None:

        cv2.circle(
            img,
            (center_x, center_y),
            DEAD_ZONE,
            (255, 255, 255),
            2
        )

        cv2.circle(
            img,
            (center_x, center_y),
            6,
            (0, 0, 255),
            -1
        )

    # ==========================================
    # GAME-READY HUD SYSTEM
    # ==========================================
    
    # Draw semi-transparent background box for HUD - SMALLER, compact size
    overlay = img.copy()
    cv2.rectangle(overlay, (10, 10), (280, 160), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.5, img, 0.5, 0, img)
    
    # Draw HUD border
    cv2.rectangle(img, (10, 10), (280, 160), (80, 80, 80), 2)
    
    # FPS Counter (small, cyan)
    cv2.putText(
        img,
        f"FPS: {fps}",
        (15, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.4,
        (255, 255, 0),
        1
    )
    
    # LEFT HAND - Movement with key display and cooldown
    left_hand_keys = ", ".join(direction_keys_pressed) if direction_keys_pressed else "none"
    direction_cooldown_remaining = max(0, DIRECTION_COOLDOWN - (current_time - last_direction_time))
    
    if direction_cooldown_remaining > 0:
        cv2.putText(
            img,
            f"L-HAND: {left_hand_keys} CD:{direction_cooldown_remaining:.1f}s",
            (15, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.35,
            (100, 200, 255),
            1
        )
    else:
        cv2.putText(
            img,
            f"L-HAND: {left_hand_keys}",
            (15, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (100, 200, 255),
            1
        )
    
    # MOVE Display (large, green) - using ASCII symbols that work in OpenCV
    direction_colors = {
        "CENTER": (100, 100, 100),
        "UP": (0, 255, 0),
        "DOWN": (0, 255, 0),
        "LEFT": (0, 255, 0),
        "RIGHT": (0, 255, 0),
        "UP_LEFT": (0, 255, 0),
        "UP_RIGHT": (0, 255, 0),
        "DOWN_LEFT": (0, 255, 0),
        "DOWN_RIGHT": (0, 255, 0)
    }
    
    direction_symbols = {
        "CENTER": "O",
        "UP": "^",
        "DOWN": "v",
        "LEFT": "<",
        "RIGHT": ">",
        "UP_LEFT": "\\",
        "UP_RIGHT": "/",
        "DOWN_LEFT": "/",
        "DOWN_RIGHT": "\\"
    }
    
    move_color = direction_colors.get(stable_direction, (0, 255, 0))
    move_symbol = direction_symbols.get(stable_direction, "O")
    
    cv2.putText(
        img,
        f"{stable_direction} [{move_symbol}]",
        (15, 65),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        move_color,
        2
    )
    
    # RIGHT HAND - Action with key display
    combat_key = ""
    if current_intent == "PUNCH":
        combat_key = " (K)"
    elif current_intent == "KICK":
        combat_key = " (L)"
    
    cv2.putText(
        img,
        f"R-HAND:{combat_key}",
        (15, 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.4,
        (100, 200, 255),
        1
    )
    
    # ACTION Display - compact
    if current_intent != "NONE":
        action_color = (0, 165, 255)  # Orange when intent active
        action_text = f"{current_gesture}"
    elif current_gesture != "NONE":
        action_color = (0, 255, 255)  # Yellow when detected
        action_text = f"{current_gesture}"
    else:
        action_color = (100, 100, 100)  # Gray when none
        action_text = "NONE"
    
    cv2.putText(
        img,
        action_text,
        (15, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        action_color,
        2
    )
    
    # COOLDOWN indicator - compact
    punch_cooldown_remaining = max(0, PUNCH_COOLDOWN - (current_time - last_punch_time))
    kick_cooldown_remaining = max(0, KICK_COOLDOWN - (current_time - last_kick_time))
    
    if punch_cooldown_remaining > 0:
        cv2.putText(
            img,
            f"CD:{punch_cooldown_remaining:.1f}s",
            (15, 130),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.35,
            (255, 100, 100),
            1
        )
    elif kick_cooldown_remaining > 0:
        cv2.putText(
            img,
            f"CD:{kick_cooldown_remaining:.1f}s",
            (15, 130),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.35,
            (255, 100, 100),
            1
        )
    
    # Instructions - bottom of HUD
    cv2.putText(
        img,
        "C:cal Q:quit",
        (15, 153),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.35,
        (0, 255, 255),
        1
    )

    cv2.imshow("Shadow Fight Virtual Joystick", img)

    # Use a very short wait and don't steal focus
    key = cv2.waitKey(1) & 0xFF
    
    # Make sure OpenCV window doesn't steal focus from game/notepad
    cv2.setWindowProperty("Shadow Fight Virtual Joystick", cv2.WND_PROP_TOPMOST, 0)

    # ==========================================
    # CALIBRATION (10-FRAME AVERAGE SYSTEM)
    # ==========================================
    # Start calibration on 'C' key press
    if key == ord('c'):
        if current_tip_x is not None:
            calibration_mode = True
            calibration_buffer_x.clear()
            calibration_buffer_y.clear()
            print("CALIBRATION STARTED - Hold steady for 10 frames...")
    
    # Continue calibration if in calibration mode
    if calibration_mode and current_tip_x is not None:
        # Collect frames
        calibration_buffer_x.append(current_tip_x)
        calibration_buffer_y.append(current_tip_y)
        
        # After 10 frames, calculate average
        if len(calibration_buffer_x) >= 10:
            center_x = int(sum(calibration_buffer_x) / len(calibration_buffer_x))
            center_y = int(sum(calibration_buffer_y) / len(calibration_buffer_y))
            
            direction_buffer.clear()
            calibration_mode = False
            
            print(f"✓ CENTER CALIBRATED: ({center_x}, {center_y})")
    
    if key == ord('q'):
        break

# ==========================================
# CLEANUP
# ==========================================
log_file.write("\n=== Session Ended ===\n")
log_file.close()
cap.release()
cv2.destroyAllWindows()
print("\nGame control log saved to: game_control_log.txt")
print("All keys released. Safe exit.")






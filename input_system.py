# ==========================================
# INPUT SYSTEM MODULE
# Handles input detection, gesture classification, intent generation, and stream insertion
# ==========================================

import math
from collections import deque, Counter

# ==========================================
# COOLDOWN STATE
# ==========================================
last_punch_time = 0.0
last_kick_time = 0.0

# Import constants from config
from config import GESTURE_STABILITY_THRESHOLD, INTENT_TIMEOUT, DEAD_ZONE

# ==========================================
# JOYSTICK STATE
# ==========================================
center_x = None
center_y = None

direction_buffer = deque(maxlen=3)

# Calibration system (10-frame average)
calibration_buffer_x = deque(maxlen=10)
calibration_buffer_y = deque(maxlen=10)
calibration_mode = False

# ==========================================
# GESTURE BUFFER AND INTENT STATE
# ==========================================
# Gesture buffer for detection stability (5-frame majority vote)
gesture_buffer = deque(maxlen=5)

# Intent system - converts stable gestures to actionable intents
current_intent = "NONE"
intent_timestamp = 0.0

# Gesture stability tracking
gesture_stable_time = 0.0

# Hand tracking state
right_hand_found = False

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
# GESTURE BUFFER SYSTEM (5-FRAME MAJORITY VOTE)
# ==========================================
def update_gesture_buffer(detected_gesture):
    """
    Update gesture buffer and calculate majority vote.
    Returns current stable gesture based on buffer.
    """
    global gesture_buffer, right_hand_found
    
    # Handle hand loss
    if not right_hand_found:
        detected_gesture = "NONE"
        gesture_buffer.clear()
        reset_intent()
    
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
    
    return current_gesture

def clear_gesture_buffer():
    """Clear gesture buffer (called on hand loss)"""
    global gesture_buffer
    gesture_buffer.clear()

def set_right_hand_found(found):
    """Update right hand detection state"""
    global right_hand_found
    right_hand_found = found

# ==========================================
# INTENT GENERATION (CONVERTS GESTURE TO INTENT)
# ==========================================
def generate_intent(current_gesture, current_time):
    """
    Generate intent from stable gesture with 150ms stability threshold.
    Returns current intent and whether it's newly created.
    """
    global current_intent, intent_timestamp, gesture_stable_time
    
    intent_created = False
    
    # Only create intent when gesture is stable for threshold time
    if current_gesture != "NONE":
        # Check if this gesture has been stable long enough
        time_held = current_time - gesture_stable_time
        
        if time_held >= GESTURE_STABILITY_THRESHOLD:
            # Gesture is stable - create intent if needed
            if current_intent != current_gesture:
                current_intent = current_gesture
                intent_timestamp = current_time
                intent_created = True
                print(f"→ INTENT: {current_intent}")
            else:
                # Intent matches current gesture - keep it fresh
                intent_timestamp = current_time
    else:
        # No gesture - reset stability timer
        gesture_stable_time = current_time
    
    # Clear expired intents
    if current_intent != "NONE":
        if current_time - intent_timestamp > INTENT_TIMEOUT:
            current_intent = "NONE"
    
    return current_intent, intent_created

def reset_intent():
    """Reset intent state (called on hand loss)"""
    global current_intent, gesture_stable_time
    current_intent = "NONE"
    gesture_stable_time = 0.0


# ==========================================
# COOLDOWN MANAGEMENT AND INPUT STREAM INSERTION
# ==========================================
def apply_cooldowns_and_insert(current_intent, current_time, input_stream, punch_cooldown, kick_cooldown):
    """
    Apply cooldown validation and insert events into input stream.
    
    Args:
        current_intent: Current intent string ("PUNCH", "KICK", or "NONE")
        current_time: Current timestamp (float)
        input_stream: Input stream deque to insert events into
        punch_cooldown: PUNCH cooldown duration in seconds
        kick_cooldown: KICK cooldown duration in seconds
    
    Returns:
        pending_input: The input type that was inserted (or None if blocked by cooldown)
    """
    global last_punch_time, last_kick_time
    
    pending_input = None
    
    if current_intent == "PUNCH":
        if current_time - last_punch_time > punch_cooldown:
            pending_input = 'PUNCH'
            last_punch_time = current_time
    
    elif current_intent == "KICK":
        if current_time - last_kick_time > kick_cooldown:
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
    
    return pending_input

# ==========================================
# JOYSTICK DIRECTION PROCESSING
# ==========================================
def process_joystick_direction(left_hand_tip_x, left_hand_tip_y):
    """
    Process left hand index finger tip position to calculate stable direction.
    Uses 3-frame majority vote for stability.
    
    Args:
        left_hand_tip_x: Current index finger tip X coordinate (int or None)
        left_hand_tip_y: Current index finger tip Y coordinate (int or None)
    
    Returns:
        stable_direction: String representing current stable direction
    """
    global center_x, center_y, direction_buffer
    
    stable_direction = "CENTER"
    
    if left_hand_tip_x is not None and left_hand_tip_y is not None:
        if center_x is not None and center_y is not None:
            dx = left_hand_tip_x - center_x
            dy = left_hand_tip_y - center_y
            
            raw_direction = get_direction(dx, dy)
            direction_buffer.append(raw_direction)
            
            stable_direction = Counter(direction_buffer).most_common(1)[0][0]
    
    return stable_direction

def start_calibration(tip_x, tip_y):
    """
    Start calibration mode and collect first frame.
    
    Args:
        tip_x: Index finger tip X coordinate (int)
        tip_y: Index finger tip Y coordinate (int)
    
    Returns:
        bool: True if calibration started, False if no valid tip position
    """
    global calibration_mode, calibration_buffer_x, calibration_buffer_y
    
    if tip_x is None or tip_y is None:
        return False
    
    calibration_mode = True
    calibration_buffer_x.clear()
    calibration_buffer_y.clear()
    print("CALIBRATION STARTED - Hold steady for 10 frames...")
    
    # Collect first frame
    calibration_buffer_x.append(tip_x)
    calibration_buffer_y.append(tip_y)
    
    return True

def continue_calibration(tip_x, tip_y):
    """
    Continue calibration by collecting frames. Completes after 10 frames.
    
    Args:
        tip_x: Index finger tip X coordinate (int)
        tip_y: Index finger tip Y coordinate (int)
    
    Returns:
        bool: True if calibration completed, False if still collecting
    """
    global calibration_mode, calibration_buffer_x, calibration_buffer_y
    global center_x, center_y, direction_buffer
    
    if not calibration_mode:
        return False
    
    # Collect frames
    calibration_buffer_x.append(tip_x)
    calibration_buffer_y.append(tip_y)
    
    # After 10 frames, calculate average
    if len(calibration_buffer_x) >= 10:
        center_x = int(sum(calibration_buffer_x) / len(calibration_buffer_x))
        center_y = int(sum(calibration_buffer_y) / len(calibration_buffer_y))
        
        direction_buffer.clear()
        calibration_mode = False
        
        print(f"✓ CENTER CALIBRATED: ({center_x}, {center_y})")
        return True
    
    return False

def is_calibration_active():
    """Check if calibration mode is currently active"""
    return calibration_mode

def get_center():
    """Get current calibrated center coordinates"""
    return center_x, center_y

def clear_direction_buffer():
    """Clear direction buffer"""
    global direction_buffer
    direction_buffer.clear()

# ==========================================
# STATE QUERY FUNCTIONS
# ==========================================
def get_current_state():
    """
    Get current input system state information.
    
    Returns:
        dict: Dictionary containing:
            - current_gesture: String representing current stable gesture
            - current_intent: String representing current intent
            - intent_timestamp: Float timestamp when intent was created
            - right_hand_found: Boolean indicating if right hand is detected
            - gesture_stable_time: Float timestamp tracking gesture stability
            - input_stream_length: Integer count of events in stream
    """
    # Calculate current gesture from buffer (majority vote)
    current_gesture = "NONE"
    
    if len(gesture_buffer) >= 3:
        vote_result = Counter(gesture_buffer).most_common(1)[0]
        buffer_gesture = vote_result[0]
        vote_count = vote_result[1]
        
        # Accept gesture if 3+ votes
        if vote_count >= 3:
            current_gesture = buffer_gesture
    
    return {
        'current_gesture': current_gesture,
        'current_intent': current_intent,
        'intent_timestamp': intent_timestamp,
        'right_hand_found': right_hand_found,
        'gesture_stable_time': gesture_stable_time
    }

def get_joystick_direction():
    """
    Get current stable joystick direction.
    
    Returns:
        str: Current stable direction from direction buffer majority vote.
             Returns "CENTER" if no stable direction available.
    """
    if len(direction_buffer) == 0:
        return "CENTER"
    
    stable_direction = Counter(direction_buffer).most_common(1)[0][0]
    return stable_direction

def set_center(x, y):
    """
    Set calibrated center coordinates for joystick system.
    Clears direction buffer to reset direction tracking.
    
    Args:
        x: Center X coordinate (int)
        y: Center Y coordinate (int)
    
    Returns:
        None
    """
    global center_x, center_y
    
    center_x = x
    center_y = y
    direction_buffer.clear()

# ==========================================
# MAIN INTERFACE FUNCTION
# ==========================================
def process_hands(hand_results, current_time, input_stream, w, h):
    """
    Main interface function for processing MediaPipe hand detection results.
    Coordinates left hand joystick and right hand gesture detection.
    Implements hand loss handling with buffer clearing and intent reset.
    
    Args:
        hand_results: MediaPipe hand detection results
        current_time: Current timestamp (float)
        input_stream: Input stream deque to insert events into
        w: Frame width for coordinate conversion
        h: Frame height for coordinate conversion
    
    Returns:
        dict: State information containing:
            - stable_direction: Current stable joystick direction
            - current_tip_x: Left hand index finger tip X coordinate (or None)
            - current_tip_y: Left hand index finger tip Y coordinate (or None)
            - detected_gesture: Raw detected gesture this frame
            - current_gesture: Stable gesture from buffer
            - current_intent: Current intent state
            - right_hand_found: Boolean indicating right hand presence
    """
    global right_hand_found, current_intent, gesture_stable_time
    
    # Import cooldown constants
    from config import PUNCH_COOLDOWN, KICK_COOLDOWN
    
    stable_direction = "CENTER"
    current_tip_x = None
    current_tip_y = None
    detected_gesture = "NONE"
    
    # Reset right hand found state at start of frame
    right_hand_found = False
    
    # Process detected hands
    if hand_results.multi_hand_landmarks and hand_results.multi_handedness:
        
        for hand_landmarks, hand_info in zip(
            hand_results.multi_hand_landmarks,
            hand_results.multi_handedness
        ):
            hand_label = hand_info.classification[0].label
            
            # ==================================
            # LEFT HAND JOYSTICK
            # ==================================
            if hand_label == "Left":
                tip = hand_landmarks.landmark[8]
                current_tip_x = int(tip.x * w)
                current_tip_y = int(tip.y * h)
                
                # Process joystick direction
                stable_direction = process_joystick_direction(current_tip_x, current_tip_y)
            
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
        clear_gesture_buffer()
        reset_intent()
    
    # ==========================================
    # GESTURE BUFFER SYSTEM (5-FRAME MAJORITY VOTE)
    # ==========================================
    current_gesture = update_gesture_buffer(detected_gesture)
    
    # ==========================================
    # INTENT GENERATION (CONVERTS GESTURE TO INTENT)
    # ==========================================
    current_intent, intent_created = generate_intent(current_gesture, current_time)
    
    # ==========================================
    # COOLDOWN MANAGEMENT AND INPUT STREAM INSERTION
    # ==========================================
    pending_input = apply_cooldowns_and_insert(
        current_intent, 
        current_time, 
        input_stream, 
        PUNCH_COOLDOWN, 
        KICK_COOLDOWN
    )
    
    # Return state information
    return {
        'stable_direction': stable_direction,
        'current_tip_x': current_tip_x,
        'current_tip_y': current_tip_y,
        'detected_gesture': detected_gesture,
        'current_gesture': current_gesture,
        'current_intent': current_intent,
        'right_hand_found': right_hand_found
    }

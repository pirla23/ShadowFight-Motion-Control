# ==========================================
# CONFIGURATION MODULE
# Pure data storage for constants, timing parameters, and combo definitions
# ==========================================

# ==========================================
# TIMING CONSTANTS
# ==========================================
DEAD_ZONE = 40  # pixels - joystick dead zone radius

# Gesture and intent timing
GESTURE_STABILITY_THRESHOLD = 0.15  # seconds (150ms) - minimum gesture hold time before intent generation
INTENT_TIMEOUT = 0.5  # seconds - maximum time intent remains valid

# Combat action cooldowns
PUNCH_COOLDOWN = 0.50  # seconds - minimum time between consecutive punches
KICK_COOLDOWN = 0.50  # seconds - minimum time between consecutive kicks

# Combo system timing
COMBO_LOCK_DURATION = 0.6  # seconds - duration actions are blocked after combo execution
MAX_GAP_MS = 300  # milliseconds - maximum time gap between consecutive combo moves

# ==========================================
# MEDIAPIPE CONFIGURATION
# ==========================================
MEDIAPIPE_CONFIG = {
    'max_num_hands': 2,
    'min_detection_confidence': 0.5,
    'min_tracking_confidence': 0.5
}

# ==========================================
# COMBO PATTERN DEFINITIONS
# ==========================================
# Each combo is defined as (name, sequence_of_moves)
# Combos are ordered by priority (longest first)
COMBO_DEFINITIONS = [
    ("FURY_STRIKE", ["PUNCH", "PUNCH", "KICK"]),
    ("RAPID_ASSAULT", ["PUNCH", "PUNCH", "PUNCH"]),
    ("KICK_COMBO", ["KICK", "KICK", "PUNCH"]),
    ("DOUBLE_STRIKE", ["PUNCH", "KICK"]),
]

# ==========================================
# TIMING WINDOWS
# ==========================================
TIMING_WINDOWS = {
    'input_stream_window': 0.8,  # seconds - time window for checking unconsumed events
    'input_stream_maxlen': 20,  # maximum number of events in input stream
    'gesture_buffer_maxlen': 5,  # frames - gesture detection buffer size
    'direction_buffer_maxlen': 3,  # frames - joystick direction buffer size
    'calibration_frames': 10,  # frames - number of frames to average for calibration
}

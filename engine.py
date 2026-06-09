# ==========================================
# EXECUTION ENGINE MODULE
# Event utility functions for input stream processing
# ==========================================

from game_input import send_combat, send_directional_attack
from config import COMBO_DEFINITIONS, MAX_GAP_MS, COMBO_LOCK_DURATION

# ==========================================
# COMBO LOCK STATE MANAGEMENT
# ==========================================
combo_lock_until = 0.0
last_combo_name = None

def get_unconsumed_events_in_window(stream, window_sec, current_time):
    """
    Get all unconsumed events within time window.
    Returns list of events.
    """
    cutoff_time = current_time - window_sec
    return [
        event for event in stream 
        if event['timestamp'] >= cutoff_time and not event['consumed']
    ]

def consume_events(events):
    """
    Mark events as consumed to prevent reuse.
    """
    for event in events:
        event['consumed'] = True

def validate_combo_timing(events, pattern, max_gap_ms=300):
    """
    Validate combo with timing-awareness.
    Checks: order + timing gaps + unconsumed status.
    Returns (is_valid, matched_events) tuple.
    """
    if len(events) < len(pattern):
        return (False, [])
    
    # Extract event types
    event_types = [e['type'] for e in events]
    
    # Find all potential matches (check from end backwards)
    for start_idx in range(len(events) - len(pattern), -1, -1):
        candidate_sequence = event_types[start_idx:start_idx + len(pattern)]
        
        if candidate_sequence == pattern:
            # Check timing gaps between moves
            matched_events = events[start_idx:start_idx + len(pattern)]
            
            timing_valid = True
            for i in range(1, len(matched_events)):
                gap = (matched_events[i]['timestamp'] - matched_events[i-1]['timestamp']) * 1000
                if gap > max_gap_ms:
                    timing_valid = False
                    break
            
            if timing_valid:
                return (True, matched_events)
    
    return (False, [])

def check_combo_with_timing(stream, current_time):
    """
    Check for combo patterns with proper timing validation.
    Returns (combo_name, matched_events) or (None, []).
    """
    # Get unconsumed events in window
    unconsumed = get_unconsumed_events_in_window(stream, 0.8, current_time)
    
    # Check each combo pattern
    for combo_name, pattern in COMBO_DEFINITIONS:
        is_valid, matched_events = validate_combo_timing(unconsumed, pattern, max_gap_ms=MAX_GAP_MS)
        
        if is_valid:
            return (combo_name, matched_events)
    
    return (None, [])

def resolve_inputs(stream, current_time, combo_locked, current_direction="CENTER"):
    """
    Single resolution function - processes stream and executes actions.
    SMART ATTACK SYSTEM:
    - Simple directions (UP/DOWN/LEFT/RIGHT) = Movement only (no special moves)
    - Diagonal directions + attack = Special moves (UP_RIGHT + PUNCH = special attack)
    - CENTER + attack = Standing attack
    
    Returns: (action_executed, new_combo_lock_time, combo_name)
    """
    global combo_lock_until
    
    # Check if combo lock is active
    if combo_locked:
        return (False, combo_lock_until, None)
    
    # 1. Check for combos first (priority)
    detected_combo, matched_events = check_combo_with_timing(list(stream), current_time)
    
    if detected_combo and matched_events:
        # COMBO DETECTED - Execute and consume
        print(f"🔥 COMBO: {detected_combo}")
        
        sequence_str = " → ".join([e['type'] for e in matched_events])
        gaps = [f"{int((matched_events[i]['timestamp'] - matched_events[i-1]['timestamp']) * 1000)}ms" 
                for i in range(1, len(matched_events))]
        print(f"   Seq: {sequence_str}")
        print(f"   Gap: {', '.join(gaps)}")
        
        # Execute combo
        send_combat('COMBO')
        
        # Consume matched events
        consume_events(matched_events)
        
        # Activate combo lock
        new_lock_time = current_time + COMBO_LOCK_DURATION
        
        return (True, new_lock_time, detected_combo)
    
    # 2. Check for single unconsumed actions
    unconsumed = get_unconsumed_events_in_window(list(stream), 0.8, current_time)
    
    if len(unconsumed) > 0:
        # Execute oldest unconsumed action
        oldest = unconsumed[0]
        action_type = oldest['type']
        
        # Define which directions trigger special moves
        # ONLY diagonal directions = special moves
        # Simple directions (UP/DOWN/LEFT/RIGHT) = normal attack (movement handled separately)
        special_move_directions = ["UP_RIGHT", "UP_LEFT", "DOWN_RIGHT", "DOWN_LEFT"]
        
        # Execute with directional attack support
        if action_type == 'PUNCH':
            if current_direction in special_move_directions:
                # SPECIAL MOVE: Diagonal + Punch
                keys_sent = send_directional_attack(current_direction, 'PUNCH')
                if keys_sent:
                    print(f"⚡ SPECIAL: {current_direction} PUNCH → Keys: {keys_sent}")
                else:
                    send_combat('PUNCH')
                    print(f"✓ PUNCH (K)")
            else:
                # NORMAL PUNCH: Standing or moving (simple directions)
                send_combat('PUNCH')
                print(f"✓ PUNCH (K)")
                
        elif action_type == 'KICK':
            if current_direction in special_move_directions:
                # SPECIAL MOVE: Diagonal + Kick
                keys_sent = send_directional_attack(current_direction, 'KICK')
                if keys_sent:
                    print(f"⚡ SPECIAL: {current_direction} KICK → Keys: {keys_sent}")
                else:
                    send_combat('KICK')
                    print(f"✓ KICK (L)")
            else:
                # NORMAL KICK: Standing or moving (simple directions)
                send_combat('KICK')
                print(f"✓ KICK (L)")
        
        # Consume this event
        oldest['consumed'] = True
        
        return (True, combo_lock_until, None)
    
    return (False, combo_lock_until, None)

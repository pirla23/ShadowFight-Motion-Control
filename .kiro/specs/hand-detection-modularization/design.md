# Design Document: Hand Detection Modularization

## Overview

This design modularizes the existing 600-line monolithic hand detection engine into a clean 4-file architecture to support Phase 4.1 features. The modularization maintains all current functionality while achieving clear separation of responsibilities: orchestration, input processing, execution engine, and configuration data. This architecture enables independent testing of components and prepares the system for the upcoming move resolution engine, cancel system, and priority resolver.

## Architecture

```mermaid
graph TD
    A[main.py<br/>Orchestration Loop] --> B[input_system.py<br/>Input Processing]
    A --> C[engine.py<br/>Execution Engine]
    A --> D[config.py<br/>Configuration Data]
    B --> D
    C --> D
    
    B --> E[MediaPipe<br/>Hand Detection]
    B --> F[Gesture Buffer<br/>5-Frame Majority Vote]
    B --> G[Intent Generation<br/>150ms Stability]
    B --> H[Input Stream<br/>Event Insertion]
    
    C --> I[resolve_inputs()<br/>Core Function]
    C --> J[Timing Validation<br/>300ms Max Gaps]
    C --> K[Event Consumption<br/>Prevention Model]
    C --> L[Move Matching<br/>Combo Detection]
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff3e0
```

## Sequence Diagrams

### Main Processing Loop

```mermaid
sequenceDiagram
    participant M as main.py
    participant I as input_system.py
    participant E as engine.py
    participant C as config.py
    
    M->>M: capture_frame()
    M->>I: process_hands(results, current_time)
    I->>I: detect_gestures(hand_landmarks)
    I->>I: update_gesture_buffer()
    I->>I: generate_intent()
    I->>I: insert_to_stream()
    I-->>M: input_stream_updated
    M->>E: resolve_inputs(stream, current_time)
    E->>E: check_combos()
    E->>E: validate_timing()
    E->>E: execute_actions()
    E->>E: consume_events()
    E-->>M: execution_result
    M->>M: render_hud()
```

### Input Processing Flow

```mermaid
sequenceDiagram
    participant H as Hand Detection
    participant G as Gesture Buffer
    participant S as Stability Timer
    participant I as Intent Generator
    participant ST as Input Stream
    
    H->>G: raw_gesture
    G->>G: majority_vote(5_frames)
    G->>S: stable_gesture
    S->>S: check_threshold(150ms)
    S->>I: validated_gesture
    I->>I: apply_cooldowns()
    I->>ST: insert_event()
    ST-->>ST: event{type, timestamp, consumed}
```

## Components and Interfaces

### Component 1: main.py (Orchestration)

**Purpose**: Minimal orchestration loop handling camera capture, coordination, and HUD rendering

**Interface**:
```pascal
PROCEDURE main_loop()
  INPUT: None
  OUTPUT: None
  
  SEQUENCE
    initialize_camera()
    
    WHILE NOT quit_requested DO
      frame ← capture_frame()
      hand_results ← mediapipe_process(frame)
      
      input_system.process_hands(hand_results, current_time)
      execution_result ← engine.resolve_inputs(input_stream, current_time)
      
      render_hud(frame, input_system.get_state(), execution_result)
      
      handle_key_input()
    END WHILE
    
    cleanup_resources()
  END SEQUENCE
END PROCEDURE
```

**Responsibilities**:
- Camera capture and frame processing
- MediaPipe initialization and hand detection
- Coordination between input_system and engine
- HUD rendering and display
- Calibration system management
- Resource cleanup

### Component 2: input_system.py (Input Processing)

**Purpose**: Handles all input detection, gesture classification, intent generation, and stream insertion

**Interface**:
```pascal
PROCEDURE process_hands(hand_results, current_time)
  INPUT: hand_results (MediaPipe results), current_time (float)
  OUTPUT: None (updates internal state and input_stream)
  
PROCEDURE get_joystick_direction(left_hand_landmarks)
  INPUT: left_hand_landmarks
  OUTPUT: direction (String)
  
PROCEDURE detect_right_hand_gesture(right_hand_landmarks)
  INPUT: right_hand_landmarks
  OUTPUT: gesture (String: "PUNCH", "KICK", or "NONE")
  
PROCEDURE get_current_state()
  INPUT: None
  OUTPUT: state_info (Dictionary with gesture, intent, stream info)
  
PROCEDURE set_center(x, y)
  INPUT: x (int), y (int) 
  OUTPUT: None
```

**Responsibilities**:
- MediaPipe hand landmark processing
- Left hand joystick direction calculation
- Right hand gesture detection (PUNCH/KICK/NONE)
- 5-frame majority vote gesture buffer
- Intent generation with 150ms stability threshold
- Combat cooldown management (PUNCH_COOLDOWN, KICK_COOLDOWN)
- Input stream event insertion
- Calibration data management

### Component 3: engine.py (Execution Engine)

**Purpose**: Core execution engine handling move resolution, timing validation, and event consumption

**Interface**:
```pascal
PROCEDURE resolve_inputs(input_stream, current_time)
  INPUT: input_stream (deque), current_time (float)
  OUTPUT: execution_result (Dictionary with action_executed, combo_lock_time, combo_name)
  
PROCEDURE check_combo_with_timing(stream, current_time)
  INPUT: stream (list), current_time (float)
  OUTPUT: (combo_name, matched_events) or (None, [])
  
PROCEDURE validate_combo_timing(events, pattern, max_gap_ms)
  INPUT: events (list), pattern (list), max_gap_ms (int)
  OUTPUT: (is_valid, matched_events) tuple
  
PROCEDURE get_unconsumed_events_in_window(stream, window_sec, current_time)
  INPUT: stream (list), window_sec (float), current_time (float)
  OUTPUT: unconsumed_events (list)
  
PROCEDURE consume_events(events)
  INPUT: events (list)
  OUTPUT: None (marks events as consumed)
```

**Responsibilities**:
- Single source resolve_inputs() function
- Combo pattern matching (FURY_STRIKE, RAPID_ASSAULT, KICK_COMBO, DOUBLE_STRIKE)
- Timing validation with 300ms maximum gaps
- Event consumption model
- Combo lock duration management
- Action execution (pyautogui key presses)
- Priority handling (combos before single actions)

### Component 4: config.py (Configuration Data)

**Purpose**: Pure data storage for constants, move definitions, timing windows, and configuration

**Interface**:
```pascal
CONSTANT DEAD_ZONE: Integer = 40
CONSTANT GESTURE_STABILITY_THRESHOLD: Float = 0.15
CONSTANT PUNCH_COOLDOWN: Float = 0.50
CONSTANT KICK_COOLDOWN: Float = 0.50
CONSTANT COMBO_LOCK_DURATION: Float = 0.6
CONSTANT INTENT_TIMEOUT: Float = 0.5

DATA_STRUCTURE combo_definitions: Array of (String, Array of String)
DATA_STRUCTURE mediapipe_config: Dictionary
DATA_STRUCTURE timing_windows: Dictionary
```

**Responsibilities**:
- All numerical constants (cooldowns, thresholds, timeouts)
- Combo pattern definitions
- MediaPipe configuration parameters
- Timing window specifications
- Dead zone and calibration settings
- No functions or logic - pure data only

## Data Models

### InputEvent Model

```pascal
STRUCTURE InputEvent
  type: String           // "PUNCH", "KICK"
  timestamp: Float       // Unix timestamp
  consumed: Boolean      // Consumption flag for engine
END STRUCTURE
```

**Validation Rules**:
- type must be one of valid gesture types
- timestamp must be positive float
- consumed defaults to False

### GestureState Model

```pascal
STRUCTURE GestureState
  current_gesture: String      // Raw detected gesture
  current_intent: String       // Stable intent for execution
  intent_timestamp: Float      // When intent was created
  gesture_stable_time: Float   // Stability tracking
  right_hand_found: Boolean    // Hand presence flag
END STRUCTURE
```

**Validation Rules**:
- All string fields must be non-null
- Timestamps must be positive floats
- right_hand_found boolean flag

### JoystickState Model

```pascal
STRUCTURE JoystickState
  center_x: Integer OR NULL    // Calibrated center X
  center_y: Integer OR NULL    // Calibrated center Y
  current_direction: String    // Current stable direction
  direction_buffer: Deque      // 3-frame direction buffer
END STRUCTURE
```

**Validation Rules**:
- Center coordinates null until calibrated
- direction must be valid 8-directional or "CENTER"
- direction_buffer maximum length 3

## Algorithmic Pseudocode

### Main Processing Algorithm

```pascal
ALGORITHM main_processing_loop()
INPUT: None
OUTPUT: None

BEGIN
  initialize_components()
  
  WHILE NOT quit_requested DO
    ASSERT camera_initialized AND components_ready
    
    // Step 1: Capture and process frame
    frame ← capture_camera_frame()
    hand_results ← mediapipe.process(frame)
    current_time ← get_current_time()
    
    // Step 2: Process input detection
    input_system.process_hands(hand_results, current_time)
    
    // Step 3: Execute engine resolution
    execution_result ← engine.resolve_inputs(input_stream, current_time)
    
    // Step 4: Render HUD and display
    render_hud(frame, input_system.get_state(), execution_result)
    display_frame(frame)
    
    // Step 5: Handle user input
    handle_calibration_and_quit()
    
    ASSERT frame_processed AND hud_rendered
  END WHILE
  
  cleanup_resources()
END
```

**Preconditions**:
- Camera device available and accessible
- MediaPipe hands module properly initialized
- All component modules imported and configured

**Postconditions**:
- Camera resources properly released
- All windows closed
- Components cleanly shut down

**Loop Invariants**:
- Camera remains initialized throughout execution
- input_stream maintains consistent state
- HUD always reflects current system state

### Input Processing Algorithm

```pascal
ALGORITHM process_hands(hand_results, current_time)
INPUT: hand_results (MediaPipe results), current_time (float)
OUTPUT: None (side effects: updates gesture_state, input_stream)

BEGIN
  ASSERT hand_results IS_VALID AND current_time > 0
  
  // Initialize frame state
  detected_gesture ← "NONE"
  right_hand_found ← false
  
  // Process each detected hand
  IF hand_results.multi_hand_landmarks IS_NOT_EMPTY THEN
    FOR each (hand_landmarks, hand_info) IN hand_results DO
      hand_label ← hand_info.classification[0].label
      
      // Left hand: joystick processing
      IF hand_label = "Left" THEN
        direction ← process_joystick(hand_landmarks)
        update_direction_buffer(direction)
      
      // Right hand: gesture detection  
      ELSIF hand_label = "Right" THEN
        right_hand_found ← true
        detected_gesture ← detect_right_hand_action(hand_landmarks)
      END IF
    END FOR
  END IF
  
  // Handle hand loss
  IF NOT right_hand_found THEN
    detected_gesture ← "NONE"
    clear_gesture_buffer()
    current_intent ← "NONE"
  END IF
  
  // Update gesture buffer (5-frame majority vote)
  gesture_buffer.append(detected_gesture)
  current_gesture ← calculate_majority_vote(gesture_buffer)
  
  // Intent generation with stability threshold
  IF current_gesture ≠ "NONE" THEN
    time_held ← current_time - gesture_stable_time
    
    IF time_held ≥ GESTURE_STABILITY_THRESHOLD THEN
      IF current_intent ≠ current_gesture THEN
        current_intent ← current_gesture
        intent_timestamp ← current_time
      END IF
    END IF
  ELSE
    gesture_stable_time ← current_time
  END IF
  
  // Clear expired intents
  IF current_intent ≠ "NONE" AND 
     current_time - intent_timestamp > INTENT_TIMEOUT THEN
    current_intent ← "NONE"
  END IF
  
  // Insert events into stream with cooldowns
  pending_input ← apply_cooldowns(current_intent, current_time)
  
  IF pending_input IS_NOT_NULL THEN
    event ← create_input_event(pending_input, current_time)
    input_stream.append(event)
  END IF
  
  ASSERT gesture_buffer.length ≤ 5
  ASSERT input_stream_consistent
END
```

**Preconditions**:
- hand_results is valid MediaPipe result object
- current_time is positive float value
- gesture_buffer and input_stream are properly initialized

**Postconditions**:
- gesture_state updated with current frame information
- input_stream contains new events if gestures detected
- All timing thresholds properly enforced

**Loop Invariants**:
- gesture_buffer maintains maximum length of 5
- All timestamps are monotonically increasing
- input_stream events maintain chronological order

### Engine Resolution Algorithm

```pascal
ALGORITHM resolve_inputs(input_stream, current_time)
INPUT: input_stream (deque), current_time (float)
OUTPUT: (action_executed, combo_lock_time, combo_name)

BEGIN
  ASSERT input_stream IS_VALID AND current_time > 0
  
  // Check combo lock status
  IF current_time < combo_lock_until THEN
    RETURN (false, combo_lock_until, null)
  END IF
  
  // Priority 1: Check for combo patterns
  (detected_combo, matched_events) ← check_combo_with_timing(input_stream, current_time)
  
  IF detected_combo IS_NOT_NULL AND matched_events IS_NOT_EMPTY THEN
    // Execute combo
    execute_combo_action(detected_combo)
    consume_events(matched_events)
    
    // Activate combo lock
    new_lock_time ← current_time + COMBO_LOCK_DURATION
    
    RETURN (true, new_lock_time, detected_combo)
  END IF
  
  // Priority 2: Check for single unconsumed actions
  unconsumed ← get_unconsumed_events_in_window(input_stream, 0.8, current_time)
  
  IF unconsumed.length > 0 THEN
    oldest_event ← unconsumed[0]
    
    // Execute single action
    execute_single_action(oldest_event.type)
    oldest_event.consumed ← true
    
    RETURN (true, combo_lock_until, null)
  END IF
  
  // No actions to execute
  RETURN (false, combo_lock_until, null)
  
  ASSERT all_executed_events_consumed
END
```

**Preconditions**:
- input_stream contains valid InputEvent objects
- current_time is positive and represents current system time
- combo_lock_until is valid timestamp or 0

**Postconditions**:
- At most one action executed per call
- All executed events marked as consumed
- Combo lock properly managed

**Loop Invariants**:
- Event consumption maintains stream integrity
- Timing windows consistently enforced
- Priority order: combos before single actions

### Combo Validation Algorithm

```pascal
ALGORITHM validate_combo_timing(events, pattern, max_gap_ms)
INPUT: events (list of InputEvent), pattern (list of String), max_gap_ms (integer)
OUTPUT: (is_valid, matched_events) tuple

BEGIN
  ASSERT events.length ≥ 0 AND pattern.length > 0 AND max_gap_ms > 0
  
  IF events.length < pattern.length THEN
    RETURN (false, [])
  END IF
  
  event_types ← extract_types(events)
  
  // Search from end backwards for most recent match
  FOR start_idx FROM (events.length - pattern.length) DOWN TO 0 DO
    candidate_sequence ← event_types[start_idx:start_idx + pattern.length]
    
    IF candidate_sequence = pattern THEN
      matched_events ← events[start_idx:start_idx + pattern.length]
      
      // Validate timing gaps between consecutive events
      timing_valid ← true
      
      FOR i FROM 1 TO matched_events.length - 1 DO
        gap_ms ← (matched_events[i].timestamp - matched_events[i-1].timestamp) * 1000
        
        IF gap_ms > max_gap_ms THEN
          timing_valid ← false
          BREAK
        END IF
      END FOR
      
      IF timing_valid THEN
        RETURN (true, matched_events)
      END IF
    END IF
  END FOR
  
  RETURN (false, [])
  
  ASSERT result_consistent_with_input
END
```

**Preconditions**:
- events list contains valid InputEvent objects with timestamps
- pattern contains valid gesture type strings
- max_gap_ms is positive integer

**Postconditions**:
- If valid, matched_events contains exactly pattern.length events
- All matched events satisfy timing constraints
- Events returned in chronological order

**Loop Invariants**:
- All previously checked sequences failed validation
- matched_events maintains chronological order
- Gap calculations remain consistent

## Key Functions with Formal Specifications

### Function 1: detect_right_hand_action()

```pascal
FUNCTION detect_right_hand_action(hand_landmarks)
INPUT: hand_landmarks (MediaPipe landmarks)
OUTPUT: gesture_type (String: "PUNCH", "KICK", or NULL)
```

**Preconditions:**
- hand_landmarks is valid MediaPipe hand landmarks object
- landmarks contain all required finger tip and PIP joint positions
- coordinates are normalized (0.0 to 1.0 range)

**Postconditions:**
- Returns "PUNCH" if and only if all fingers are folded (strict fist)
- Returns "KICK" if and only if all fingers are extended (open palm) 
- Returns NULL for partial gestures or invalid hand positions
- No side effects on input landmarks

**Loop Invariants:**
- For validation loops: All previously checked finger positions remain consistent

### Function 2: get_unconsumed_events_in_window()

```pascal
FUNCTION get_unconsumed_events_in_window(stream, window_sec, current_time)
INPUT: stream (list), window_sec (float), current_time (float)
OUTPUT: unconsumed_events (list)
```

**Preconditions:**
- stream contains valid InputEvent objects
- window_sec is positive float
- current_time is positive float representing current system time
- All events in stream have valid timestamps

**Postconditions:**
- Returns only events within specified time window
- All returned events have consumed=false
- Events returned in chronological order
- No mutations to input stream

**Loop Invariants:** 
- All previously processed events satisfy time window constraint
- Filter conditions remain consistent throughout iteration

### Function 3: consume_events()

```pascal
FUNCTION consume_events(events)
INPUT: events (list of InputEvent)
OUTPUT: None (mutates input events)
```

**Preconditions:**
- events list contains valid InputEvent objects
- All events have consumed field (boolean)

**Postconditions:**
- All input events have consumed=true
- No other event fields modified
- List structure remains unchanged

**Loop Invariants:**
- All previously processed events have consumed=true
- Event order and structure preserved

## Example Usage

```pascal
// Example 1: Basic main loop usage
SEQUENCE
  camera ← initialize_camera()
  input_system ← InputSystem()
  engine ← Engine()
  
  WHILE running DO
    frame ← camera.capture()
    hand_results ← mediapipe.process(frame)
    
    input_system.process_hands(hand_results, current_time())
    result ← engine.resolve_inputs(input_stream, current_time())
    
    render_hud(frame, input_system.get_state(), result)
    display(frame)
  END WHILE
END SEQUENCE

// Example 2: Engine testing with fake input
SEQUENCE
  engine ← Engine()
  test_stream ← create_test_stream([
    {type: "PUNCH", timestamp: 1.0, consumed: false},
    {type: "PUNCH", timestamp: 1.2, consumed: false},
    {type: "KICK", timestamp: 1.4, consumed: false}
  ])
  
  result ← engine.resolve_inputs(test_stream, 1.5)
  
  IF result.combo_name = "FURY_STRIKE" THEN
    DISPLAY "Combo test passed"
  END IF
END SEQUENCE

// Example 3: Input system gesture processing
SEQUENCE
  input_system ← InputSystem()
  fake_landmarks ← create_fist_landmarks()
  
  FOR frame FROM 1 TO 5 DO
    input_system.process_hands(fake_landmarks, frame * 0.1)
  END FOR
  
  state ← input_system.get_state()
  IF state.current_gesture = "PUNCH" THEN
    DISPLAY "Gesture detection working"
  END IF
END SEQUENCE
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Based on the current system behavior and requirements, these properties must be preserved during modularization:

### Property 1: Gesture Classification Consistency

*For any* hand landmark configuration, the gesture classification output shall be deterministic: all folded fingers produces PUNCH, all extended fingers produces KICK, and mixed configurations produce NONE.

**Validates: Requirements 2.1, 8.1, 8.2, 8.3**

### Property 2: Majority Vote Buffer Stability  

*For any* sequence of 5 gesture detections, the output gesture shall be the majority vote winner only when it has ≥3 occurrences, ensuring detection stability across varying input patterns.

**Validates: Requirements 2.2, 8.4, 8.5**

### Property 3: Intent Generation Timing Threshold

*For any* gesture detection sequence, intent generation shall occur if and only if the gesture remains stable for at least 150ms, preventing premature intent creation from brief gestures.

**Validates: Requirements 2.3, 6.4, 8.6**

### Property 4: Cooldown Period Enforcement  

*For any* sequence of intent generations, identical action types (PUNCH/KICK) shall be blocked for their respective cooldown periods (500ms each), preventing action spam.

**Validates: Requirements 2.4**

### Property 5: Input Stream Event Ordering

*For any* sequence of events inserted into the input stream, chronological ordering by timestamp shall be maintained, ensuring proper temporal relationships for combo detection.

**Validates: Requirements 4.2**

### Property 6: Event Consumption Invariant

*For any* event that gets executed by the engine, the consumed flag shall be set to true, preventing duplicate execution across all processing cycles.

**Validates: Requirements 4.3**

### Property 7: Stream Capacity Bounds

*For any* sequence of event insertions exceeding 20 events, the input stream shall maintain exactly 20 events maximum through automatic removal of oldest events.

**Validates: Requirements 4.4**

### Property 8: Unconsumed Event Filtering

*For any* query for events within a time window, only events with consumed=false and timestamps within the specified window shall be returned, ensuring accurate stream state.

**Validates: Requirements 4.5**

### Property 9: Combo Priority Over Single Actions

*For any* input stream state containing both valid combo patterns and single unconsumed actions, combo execution shall occur and single actions shall remain for later processing.

**Validates: Requirements 3.1**

### Property 10: Combo Timing Validation

*For any* potential combo sequence, timing gaps between consecutive moves shall be ≤300ms for the combo to be considered valid and executable.

**Validates: Requirements 3.2, 5.6**

### Property 11: Complete Event Consumption on Combo Execution

*For any* valid combo that gets executed, all constituent events in the matched sequence shall be marked as consumed, preventing partial reuse.

**Validates: Requirements 3.3, 5.7**

### Property 12: Single Action Execution Fallback

*For any* input stream with no valid combos but containing unconsumed events, the oldest unconsumed single action shall execute while preserving newer events.

**Validates: Requirements 3.4**

### Property 13: Combo Lock Duration Enforcement

*For any* combo execution, no additional actions shall execute during the subsequent 600ms combo lock period, ensuring combo exclusivity.

**Validates: Requirements 3.5**

### Property 14: Single Execution Per Cycle

*For any* engine processing cycle, at most one action (combo or single) shall execute, maintaining controlled action output rate.

**Validates: Requirements 3.6**

### Property 15: Longest Combo Pattern Priority

*For any* input stream where multiple combo patterns match the same events, the pattern with the most moves shall take execution priority over shorter patterns.

**Validates: Requirements 5.5**

### Property 16: Directional Calculation Accuracy

*For any* left hand index finger position outside the dead zone, the calculated direction shall correspond to the correct angle-based octant (UP, DOWN, LEFT, RIGHT, UP_LEFT, UP_RIGHT, DOWN_LEFT, DOWN_RIGHT).

**Validates: Requirements 9.1, 9.3**

### Property 17: Dead Zone Center Detection

*For any* left hand index finger position within the 40-pixel dead zone radius from calibrated center, the output direction shall be CENTER regardless of exact position.

**Validates: Requirements 9.2**

### Property 18: Direction Buffer Stability

*For any* sequence of 3 directional calculations, the stable direction output shall be the majority vote winner from the buffer, ensuring movement stability.

**Validates: Requirements 9.4**

### Property 19: Calibration Averaging Accuracy  

*For any* calibration sequence of 10 consecutive left hand positions, the calculated center shall be the mathematical average of all position coordinates.

**Validates: Requirements 9.5, 12.3**

### Property 20: Calibration Data Collection Completeness

*For any* calibration mode activation, exactly 10 consecutive frames of left hand position data shall be collected before center calculation occurs.

**Validates: Requirements 12.2**

### Property 21: Invalid Landmark Error Recovery

*For any* invalid or malformed hand landmark data, the system shall treat it as no hand detected for that frame and continue processing without state corruption.

**Validates: Requirements 11.3**

### Property 22: Functional Equivalence During Modularization - Gesture Detection

*For any* hand landmark input, the modularized system shall produce identical gesture classification results as the original monolithic system.

**Validates: Requirements 14.1**

### Property 23: Functional Equivalence During Modularization - Combo Execution  

*For any* input sequence, the modularized system shall execute identical combo patterns with identical timing validation as the original monolithic system.

**Validates: Requirements 14.2**

### Property 24: Functional Equivalence During Modularization - Timing Behavior

*For any* timing-dependent scenario (cooldowns, stability thresholds, combo locks), the modularized system shall maintain identical temporal behavior as the original monolithic system.

**Validates: Requirements 14.3**

## Legacy Universal Quantification Properties

The following properties were defined before requirements mapping and are maintained for completeness:

1. **Timing Constraint Property**: ∀ combo ∈ detected_combos: ∀ adjacent_events(e1, e2) ∈ combo: (e2.timestamp - e1.timestamp) ≤ 300ms

2. **Consumption Property**: ∀ event ∈ executed_events: event.consumed = true after execution

3. **Priority Property**: ∀ frame: if combo_detected AND single_action_available then execute(combo) AND NOT execute(single_action)

4. **Cooldown Property**: ∀ action_type ∈ {PUNCH, KICK}: time_since_last(action_type) ≥ cooldown(action_type) before next execution

5. **Intent Stability Property**: ∀ gesture: intent_generated(gesture) ⟹ gesture_stable_for ≥ 150ms

6. **Gesture Buffer Property**: ∀ frame: current_gesture = majority_vote(last_5_frames) AND vote_count ≥ 3

7. **Stream Integrity Property**: ∀ event ∈ input_stream: event.timestamp ≤ current_time AND event has {type, timestamp, consumed}

8. **Combo Lock Property**: ∀ combo_execution: no_actions_executed during next 600ms

9. **Hand Loss Property**: ∀ frame: NOT right_hand_detected ⟹ gesture_buffer.clear() AND current_intent = "NONE"

10. **Single Execution Property**: ∀ frame: AT_MOST_ONE action executed per resolve_inputs() call

## Error Handling

### Error Scenario 1: Camera Initialization Failure

**Condition**: Camera device not available or access denied
**Response**: Display error message and exit gracefully
**Recovery**: User must resolve camera access and restart application

### Error Scenario 2: MediaPipe Processing Failure

**Condition**: MediaPipe fails to process frame or returns invalid results
**Response**: Skip frame processing, continue with next frame
**Recovery**: System continues with reduced functionality until MediaPipe recovers

### Error Scenario 3: Invalid Hand Landmarks

**Condition**: Hand detected but landmarks are malformed or incomplete
**Response**: Treat as "no hand detected" for that frame
**Recovery**: Continue processing, wait for valid landmarks

### Error Scenario 4: Input Stream Corruption

**Condition**: Input stream contains invalid events or timing inconsistencies
**Response**: Clear corrupted events, continue with clean stream
**Recovery**: System recovers automatically, may lose some input history

## Testing Strategy

### Unit Testing Approach

Each component will be independently testable:

**input_system.py testing:**
- Mock MediaPipe hand results for gesture detection
- Test gesture buffer majority vote with known sequences
- Verify intent generation timing with controlled timestamps
- Test cooldown enforcement with rapid inputs

**engine.py testing:**
- Test resolve_inputs() with predefined event streams
- Verify combo timing validation with known event sequences
- Test event consumption marking
- Verify priority handling (combos vs single actions)

**config.py testing:**
- Verify all constants are defined and have expected types
- Test combo pattern definitions completeness

### Property-Based Testing Approach

**Property Test Library**: hypothesis (Python)

**Key Properties to Test:**
- Timing validation: Generate random event sequences, verify timing constraints
- Consumption invariants: Ensure all executed events are marked consumed
- Priority ordering: Verify combos always execute before single actions when both available
- Buffer management: Test gesture buffer with random input sequences

### Integration Testing Approach

**Full System Integration:**
- Test main.py orchestration with all components
- Verify HUD rendering reflects accurate system state
- Test calibration system with simulated user input
- End-to-end combo execution testing

**Component Integration:**
- Test input_system → engine data flow
- Verify config.py usage across all components
- Test error handling across component boundaries

## Performance Considerations

**Real-time Constraints:**
- Main loop must maintain camera frame rate (typically 30 FPS)
- resolve_inputs() must execute within single frame time budget
- Gesture buffer operations must be O(1) for append operations

**Memory Management:**
- input_stream limited to 20 events maximum (deque with maxlen)
- gesture_buffer limited to 5 frames (deque with maxlen)
- direction_buffer limited to 3 frames (deque with maxlen)

**Optimization Strategies:**
- Use deque for efficient append/pop operations
- Minimize object creation in main loop
- Cache frequently accessed configuration values

## Security Considerations

**Input Validation:**
- Validate MediaPipe results before processing
- Sanitize timing values to prevent integer overflow
- Bounds checking on coordinate calculations

**Resource Protection:**
- Proper camera resource cleanup on exit
- Exception handling for pyautogui operations
- Safe handling of configuration file access

## Dependencies

**External Libraries:**
- opencv-python: Camera capture and image processing
- mediapipe: Hand landmark detection and tracking
- pyautogui: Keyboard input simulation for game interaction

**Standard Library:**
- collections.deque: Efficient buffer management
- collections.Counter: Majority vote calculations
- math: Trigonometric calculations for direction detection
- time: Timestamp generation and timing operations

**Internal Dependencies:**
- config.py: Required by both input_system.py and engine.py
- input_system.py: Provides input_stream to engine.py via main.py coordination
- engine.py: Independent of other internal components (except config.py)
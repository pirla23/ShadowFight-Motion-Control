# Implementation Plan: Hand Detection Modularization

## Overview

This implementation plan modularizes the existing 600-line monolithic hand detection engine (main.py) into a clean 4-file architecture. The modularization follows strict MOVE-ONLY principles - we will relocate code without improving logic, preserving all existing functionality exactly. The execution order is critical: config.py first (data), then input_system.py (detection), then engine.py (execution), and finally clean main.py (orchestration).

## Tasks

- [x] 1. Create config.py module with constants and configuration data
  - [x] 1.1 Create config.py with all timing constants
    - Extract DEAD_ZONE, GESTURE_STABILITY_THRESHOLD, PUNCH_COOLDOWN, KICK_COOLDOWN, COMBO_LOCK_DURATION, INTENT_TIMEOUT constants
    - Move MediaPipe configuration parameters (max_num_hands, min_detection_confidence, min_tracking_confidence)
    - Define timing window specifications
    - _Requirements: 7.1, 7.2, 7.3, 7.4_
  
  - [x] 1.2 Add combo pattern definitions to config.py
    - Move combo_definitions list with all four patterns (FURY_STRIKE, RAPID_ASSAULT, KICK_COMBO, DOUBLE_STRIKE)
    - Include pattern sequences as list of tuples
    - Add max_gap_ms timing constraint constant
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 7.2_
  
  - [x] 1.3 Write unit tests for config.py
    - Test all constants are defined with correct types
    - Test combo pattern definitions completeness
    - Verify no executable logic exists in config
    - _Requirements: 7.4_

- [x] 2. Create input_system.py module for input processing
  - [x] 2.1 Create input_system.py with gesture detection functions
    - Move get_direction() function (8-directional calculation with dead zone)
    - Move detect_right_hand_action() function (finger position classification)
    - Preserve exact PUNCH/KICK/NONE classification logic
    - _Requirements: 2.1, 8.1, 8.2, 8.3, 9.1, 9.2, 9.3_
  
  - [x] 2.2 Add gesture buffer and intent generation system
    - Move gesture_buffer (deque maxlen=5) and majority vote logic
    - Move intent generation with 150ms stability threshold
    - Move gesture_stable_time tracking
    - Move current_intent and intent_timestamp state variables
    - _Requirements: 2.2, 2.3, 8.4, 8.5, 8.6_
  
  - [x] 2.3 Add cooldown management and input stream insertion
    - Move PUNCH_COOLDOWN and KICK_COOLDOWN enforcement logic
    - Move last_punch_time and last_kick_time tracking
    - Move input stream insertion logic with event creation
    - Preserve exact cooldown validation behavior
    - _Requirements: 2.4, 2.5, 4.1, 4.2_
  
  - [x] 2.4 Add joystick direction processing
    - Move center_x, center_y calibration state
    - Move direction_buffer (deque maxlen=3) and majority vote
    - Move calibration_buffer_x, calibration_buffer_y (10-frame averaging)
    - Move calibration_mode flag and logic
    - _Requirements: 9.4, 9.5, 12.2, 12.3_
  
  - [x] 2.5 Create process_hands() main interface function
    - Integrate MediaPipe hand processing loop
    - Coordinate left hand joystick and right hand gesture detection
    - Implement hand loss handling (clear buffers, reset intent)
    - Return updated state information
    - _Requirements: 2.6, 11.3, 15.1_
  
  - [x] 2.6 Add state query functions
    - Implement get_current_state() to return gesture, intent, stream info
    - Implement get_joystick_direction() to return stable direction
    - Implement set_center() for calibration updates
    - _Requirements: 15.1, 15.3_
  
  - [ ]* 2.7 Write property test for gesture classification consistency
    - **Property 1: Gesture Classification Consistency**
    - **Validates: Requirements 2.1, 8.1, 8.2, 8.3**
    - Test with generated hand landmark configurations
    - Verify all-folded → PUNCH, all-extended → KICK, mixed → NONE
  
  - [ ]* 2.8 Write property test for majority vote buffer stability
    - **Property 2: Majority Vote Buffer Stability**
    - **Validates: Requirements 2.2, 8.4, 8.5**
    - Test with generated sequences of 5 gesture detections
    - Verify majority winner requires ≥3 occurrences
  
  - [ ]* 2.9 Write property test for intent timing threshold
    - **Property 3: Intent Generation Timing Threshold**
    - **Validates: Requirements 2.3, 6.4, 8.6**
    - Test with controlled gesture timing sequences
    - Verify intent only generated after 150ms stability
  
  - [ ]* 2.10 Write property test for cooldown enforcement
    - **Property 4: Cooldown Period Enforcement**
    - **Validates: Requirements 2.4**
    - Test rapid intent generation sequences
    - Verify 500ms cooldown blocks identical action types

- [x] 3. Checkpoint - Verify input_system.py functionality
  - Ensure config.py and input_system.py work correctly together
  - Test gesture detection with mock MediaPipe data
  - Verify intent generation and stream insertion
  - Ask the user if questions arise

- [ ] 4. Create engine.py module for execution engine
  - [x] 4.1 Create engine.py with event utility functions
    - Move get_unconsumed_events_in_window() function
    - Move consume_events() function
    - Preserve exact time window filtering logic
    - _Requirements: 4.3, 4.5, 4.6_
  
  - [x] 4.2 Add combo validation functions
    - Move validate_combo_timing() function with 300ms gap checking
    - Move check_combo_with_timing() function with pattern matching
    - Preserve exact timing validation and priority logic
    - _Requirements: 3.2, 5.5, 5.6, 5.7_
  
  - [ ] 4.3 Create resolve_inputs() main resolution function
    - Move entire resolve_inputs() function with combo lock checking
    - Preserve combo priority over single actions
    - Maintain combo lock duration enforcement (600ms)
    - Keep single execution per cycle constraint
    - Include pyautogui action execution calls
    - _Requirements: 3.1, 3.3, 3.4, 3.5, 3.6_
  
  - [ ] 4.4 Add combo lock state management
    - Move combo_lock_until timestamp tracking
    - Move last_combo_name state variable
    - Preserve combo lock duration logic
    - _Requirements: 3.5_
  
  - [ ]* 4.5 Write property test for event consumption invariant
    - **Property 6: Event Consumption Invariant**
    - **Validates: Requirements 4.3**
    - Test execution sequences
    - Verify consumed flag set to true after execution
  
  - [ ]* 4.6 Write property test for combo priority over single actions
    - **Property 9: Combo Priority Over Single Actions**
    - **Validates: Requirements 3.1**
    - Test streams with both combos and single actions
    - Verify combo executes first, singles preserved
  
  - [ ]* 4.7 Write property test for combo timing validation
    - **Property 10: Combo Timing Validation**
    - **Validates: Requirements 3.2, 5.6**
    - Test with generated combo sequences with varying gaps
    - Verify ≤300ms gaps required for valid combos
  
  - [ ]* 4.8 Write property test for complete event consumption on combo
    - **Property 11: Complete Event Consumption on Combo Execution**
    - **Validates: Requirements 3.3, 5.7**
    - Test combo execution sequences
    - Verify all constituent events marked consumed
  
  - [ ]* 4.9 Write property test for single execution per cycle
    - **Property 14: Single Execution Per Cycle**
    - **Validates: Requirements 3.6**
    - Test with multiple unconsumed events
    - Verify at most one action per resolve_inputs() call

- [ ] 5. Checkpoint - Verify engine.py functionality
  - Test engine.py independently with fake input streams
  - Verify combo detection and timing validation
  - Test single action fallback logic
  - Ask the user if questions arise

- [ ] 6. Refactor main.py to orchestration-only
  - [~] 6.1 Update imports in main.py
    - Add imports for config, input_system, engine modules
    - Remove code that will be moved to other modules
    - Keep camera and MediaPipe initialization
    - _Requirements: 1.2, 15.3_
  
  - [~] 6.2 Initialize input_system and engine components
    - Create input_system instance or import module functions
    - Create engine instance or import module functions
    - Initialize input_stream as shared data structure
    - _Requirements: 1.2, 13.1_
  
  - [~] 6.3 Refactor main loop to use new components
    - Replace inline gesture detection with input_system.process_hands()
    - Replace inline resolution logic with engine.resolve_inputs()
    - Maintain camera capture and MediaPipe processing
    - Keep HUD rendering and display logic
    - _Requirements: 1.2, 6.1, 6.2, 15.3_
  
  - [~] 6.4 Update calibration system to use input_system
    - Refactor calibration key handler to call input_system.set_center()
    - Use input_system state for current_tip_x/y
    - Maintain 10-frame averaging behavior
    - _Requirements: 12.1, 12.3, 12.4_
  
  - [~] 6.5 Update HUD rendering to use component state
    - Fetch state from input_system.get_current_state()
    - Fetch execution results from engine resolution
    - Maintain all existing HUD display elements
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6_
  
  - [~] 6.6 Verify main.py is under 120 lines
    - Remove all moved functions and logic
    - Keep only orchestration, coordination, and display code
    - Ensure clean separation of concerns
    - _Requirements: 1.2, 14.4_

- [ ] 7. Integration testing and validation
  - [~] 7.1 Test complete system with camera
    - Run full system with actual camera input
    - Verify all gestures detected correctly
    - Test combo execution with real hand movements
    - _Requirements: 14.1, 14.2, 14.3_
  
  - [~] 7.2 Verify calibration system functionality
    - Test 10-frame averaging calibration
    - Verify joystick direction accuracy after calibration
    - Test recalibration behavior
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5_
  
  - [~] 7.3 Test error handling and recovery
    - Test camera failure handling
    - Test hand loss recovery
    - Verify resource cleanup on exit
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 13.3, 13.4, 13.5_
  
  - [ ]* 7.4 Write property test for functional equivalence - gesture detection
    - **Property 22: Functional Equivalence During Modularization - Gesture Detection**
    - **Validates: Requirements 14.1**
    - Compare modularized system gesture output with original
    - Use identical hand landmark inputs
  
  - [ ]* 7.5 Write property test for functional equivalence - combo execution
    - **Property 23: Functional Equivalence During Modularization - Combo Execution**
    - **Validates: Requirements 14.2**
    - Compare modularized system combo detection with original
    - Use identical input sequences
  
  - [ ]* 7.6 Write property test for functional equivalence - timing behavior
    - **Property 24: Functional Equivalence During Modularization - Timing Behavior**
    - **Validates: Requirements 14.3**
    - Compare timing-dependent behaviors (cooldowns, stability, locks)
    - Use controlled time sequences

- [~] 8. Final checkpoint - Complete system validation
  - Ensure all tests pass
  - Verify performance meets 30 FPS requirement
  - Confirm user experience is indistinguishable from original
  - Ask the user if questions arise

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- The implementation MUST follow the execution order: config.py → input_system.py → engine.py → main.py
- This is a MOVE-ONLY refactoring - preserve all functionality exactly, do not improve logic
- Each module must be independently testable without camera hardware
- The engine.py module must work with fake input streams for testing
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- All timing thresholds, cooldowns, and constants must be preserved exactly
- The modularized system must maintain 30 FPS minimum performance

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1", "1.2"] },
    { "id": 1, "tasks": ["1.3", "2.1"] },
    { "id": 2, "tasks": ["2.2", "2.3", "2.4"] },
    { "id": 3, "tasks": ["2.5", "2.6"] },
    { "id": 4, "tasks": ["2.7", "2.8", "2.9", "2.10", "4.1", "4.2"] },
    { "id": 5, "tasks": ["4.3", "4.4"] },
    { "id": 6, "tasks": ["4.5", "4.6", "4.7", "4.8", "4.9", "6.1"] },
    { "id": 7, "tasks": ["6.2", "6.3"] },
    { "id": 8, "tasks": ["6.4", "6.5", "6.6"] },
    { "id": 9, "tasks": ["7.1", "7.2", "7.3"] },
    { "id": 10, "tasks": ["7.4", "7.5", "7.6"] }
  ]
}
```

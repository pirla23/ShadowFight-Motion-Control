# Requirements Document

## Introduction

This document formalizes the business and technical requirements for modularizing the Phase 3.3 monolithic hand detection engine. The current system consists of a single 600-line main.py file that handles camera capture, hand detection, gesture processing, input resolution, and display rendering. This modularization effort aims to create a clean 4-file architecture that maintains all existing functionality while enabling Phase 4.1 features including move resolution engine, cancel system, and priority resolver.

The modularization is essential for system maintainability, testability, and extensibility. By separating concerns into distinct components (orchestration, input processing, execution engine, and configuration), the system will support independent testing and future feature development without compromising the robust combat input system that users rely on.

## Glossary

- **Input_System**: Component responsible for hand detection, gesture classification, and input stream management
- **Execution_Engine**: Component that processes the input stream, detects combos, and executes actions
- **Orchestrator**: Main coordination component managing camera, components, and display
- **Configuration_Store**: Pure data component containing constants, timing values, and combo definitions
- **Input_Stream**: Time-ordered sequence of combat input events with consumption tracking
- **Gesture_Buffer**: 5-frame majority vote system for stable gesture detection
- **Intent_Generator**: Subsystem that converts stable gestures to actionable intents with timing constraints
- **Combo_Engine**: Subsystem within Execution_Engine that validates move sequences and timing
- **Consumption_Model**: Event tracking system preventing duplicate action execution
- **Combat_Input**: User gesture converted to game action (PUNCH or KICK)
- **Combo_Pattern**: Predefined sequence of combat inputs that triggers special moves
- **Timing_Window**: Maximum allowable time gap between consecutive combo inputs (300ms)
- **Stability_Threshold**: Minimum duration gesture must be held before intent generation (150ms)
- **Cooldown_Period**: Minimum time between consecutive identical actions

## Requirements

### Requirement 1: Component Architecture Separation

**User Story:** As a developer, I want the system separated into distinct architectural components, so that I can understand, test, and modify individual aspects of the hand detection system independently.

#### Acceptance Criteria

1. THE System SHALL consist of exactly four files: main.py, input_system.py, engine.py, and config.py
2. THE Orchestrator SHALL handle only camera operations, component coordination, and display rendering
3. THE Input_System SHALL handle only hand detection, gesture classification, and input stream insertion
4. THE Execution_Engine SHALL handle only input resolution, combo detection, and action execution
5. THE Configuration_Store SHALL contain only data constants with no executable logic
6. WHEN any component is modified THEN other components SHALL continue functioning without changes to their interfaces

### Requirement 2: Input Processing System

**User Story:** As a user, I want my hand gestures accurately detected and converted to game inputs, so that I can control the fighting game through natural hand movements.

#### Acceptance Criteria

1. WHEN MediaPipe detects a right hand THEN the Input_System SHALL classify the gesture as PUNCH, KICK, or NONE based on finger positions
2. WHEN a gesture is detected THEN the Input_System SHALL apply 5-frame majority vote buffering before accepting the gesture
3. WHEN a gesture is stable for 150ms THEN the Intent_Generator SHALL create an actionable intent
4. WHEN an intent is generated THEN the Input_System SHALL apply appropriate cooldown periods (500ms for PUNCH, 500ms for KICK)
5. WHEN an intent passes cooldown validation THEN the Input_System SHALL insert an event into the Input_Stream
6. WHEN right hand is lost THEN the Input_System SHALL clear all gesture buffers and reset intent state

### Requirement 3: Combat Execution Engine

**User Story:** As a user, I want my combat inputs processed with precise timing and combo detection, so that I can execute complex fighting moves reliably.

#### Acceptance Criteria

1. WHEN the Execution_Engine processes the Input_Stream THEN it SHALL prioritize combo patterns over single actions
2. WHEN a combo pattern is detected THEN the Combo_Engine SHALL validate timing constraints with maximum 300ms gaps between moves
3. WHEN a valid combo is found THEN the Execution_Engine SHALL execute the combo action and consume all matched events
4. WHEN no combo is detected THEN the Execution_Engine SHALL execute the oldest unconsumed single action
5. WHEN a combo is executed THEN the system SHALL enforce a 600ms combo lock preventing additional actions
6. THE Execution_Engine SHALL execute at most one action per processing cycle

### Requirement 4: Input Stream Management

**User Story:** As a system architect, I want input events tracked with consumption state and timing metadata, so that the system prevents duplicate action execution and maintains combat input integrity.

#### Acceptance Criteria

1. THE Input_Stream SHALL store events with type, timestamp, and consumption flag
2. WHEN events are added to the stream THEN they SHALL be ordered chronologically by timestamp
3. WHEN events are executed THEN they SHALL be marked as consumed to prevent reuse
4. THE Input_Stream SHALL maintain a maximum of 20 events using a bounded deque
5. WHEN querying for events THEN only unconsumed events within the specified time window SHALL be returned
6. THE system SHALL clean expired events automatically to maintain stream performance

### Requirement 5: Combo Pattern Recognition

**User Story:** As a user, I want to execute special combat combos through precise gesture sequences, so that I can perform advanced fighting techniques.

#### Acceptance Criteria

1. THE Combo_Engine SHALL recognize FURY_STRIKE pattern: PUNCH → PUNCH → KICK
2. THE Combo_Engine SHALL recognize RAPID_ASSAULT pattern: PUNCH → PUNCH → PUNCH
3. THE Combo_Engine SHALL recognize KICK_COMBO pattern: KICK → KICK → PUNCH  
4. THE Combo_Engine SHALL recognize DOUBLE_STRIKE pattern: PUNCH → KICK
5. WHEN multiple combo patterns match THEN the longest pattern SHALL take priority
6. WHEN validating combos THEN all consecutive move gaps SHALL be ≤ 300ms
7. WHEN a combo is detected THEN it SHALL execute immediately and consume all constituent events

### Requirement 6: Timing and Performance Constraints

**User Story:** As a user, I want the system to maintain real-time responsiveness, so that my gestures translate to game actions without noticeable delay.

#### Acceptance Criteria

1. THE system SHALL maintain camera capture at 30 FPS minimum
2. WHEN processing each frame THEN the total processing time SHALL be ≤ 33ms (one frame budget)
3. THE Gesture_Buffer SHALL provide O(1) append operations for real-time performance
4. THE Intent_Generator SHALL enforce 150ms stability threshold for gesture validation
5. THE Input_Stream SHALL use bounded collections to prevent memory growth
6. WHEN the system is running THEN it SHALL maintain consistent frame rate without degradation

### Requirement 7: Configuration Data Management

**User Story:** As a developer, I want all system constants and timing parameters centralized, so that I can adjust system behavior without modifying component logic.

#### Acceptance Criteria

1. THE Configuration_Store SHALL contain all timing constants (cooldowns, thresholds, windows)
2. THE Configuration_Store SHALL define all combo patterns and their move sequences
3. THE Configuration_Store SHALL specify MediaPipe configuration parameters
4. THE Configuration_Store SHALL contain no executable functions or logic
5. WHEN configuration values are needed THEN components SHALL import them from the Configuration_Store
6. WHEN configuration values change THEN no component logic SHALL require modification

### Requirement 8: Gesture Detection and Classification

**User Story:** As a user, I want accurate hand gesture recognition, so that my intended fighting moves are correctly detected and executed.

#### Acceptance Criteria

1. WHEN all finger tips are below their PIP joints THEN the system SHALL classify as PUNCH gesture
2. WHEN all finger tips are above their PIP joints THEN the system SHALL classify as KICK gesture  
3. WHEN finger positions are mixed THEN the system SHALL classify as NONE (no gesture)
4. THE system SHALL apply majority vote across 5 consecutive frames before accepting any gesture
5. WHEN gesture classification changes THEN the system SHALL require ≥3 votes for the new gesture
6. THE system SHALL maintain gesture stability for 150ms before generating actionable intents

### Requirement 9: Joystick Direction System

**User Story:** As a user, I want to control character movement through left hand positioning, so that I can navigate and position my character during combat.

#### Acceptance Criteria

1. WHEN left hand is detected THEN the system SHALL calculate 8-directional movement from index finger tip position
2. WHEN finger tip is within dead zone (40 pixels) THEN the system SHALL output CENTER direction
3. WHEN finger tip is outside dead zone THEN the system SHALL calculate angle-based direction (UP, DOWN, LEFT, RIGHT, UP_LEFT, UP_RIGHT, DOWN_LEFT, DOWN_RIGHT)
4. THE system SHALL apply 3-frame majority vote for stable direction output
5. WHEN center calibration is performed THEN the system SHALL average 10 consecutive frames for accuracy
6. THE system SHALL maintain calibrated center point throughout session until recalibration

### Requirement 10: System State Display and Monitoring

**User Story:** As a user, I want visual feedback about system state and detection accuracy, so that I can understand what the system is detecting and adjust my gestures accordingly.

#### Acceptance Criteria

1. THE system SHALL display current FPS in real-time
2. THE system SHALL show current joystick direction and movement state
3. THE system SHALL indicate detected gesture and intent status with color coding
4. THE system SHALL display input stream preview showing recent unconsumed events
5. WHEN combo lock is active THEN the system SHALL show remaining lock time in milliseconds
6. WHEN combos are executed THEN the system SHALL display combo name and timing information

### Requirement 11: Error Handling and Recovery

**User Story:** As a user, I want the system to handle errors gracefully and recover automatically, so that temporary issues don't interrupt my gaming session.

#### Acceptance Criteria

1. WHEN camera initialization fails THEN the system SHALL display error message and exit cleanly
2. WHEN MediaPipe processing fails THEN the system SHALL skip frame processing and continue with next frame  
3. WHEN hand landmarks are invalid THEN the system SHALL treat as no hand detected for that frame
4. WHEN input stream becomes corrupted THEN the system SHALL clear corrupted events and continue
5. THE system SHALL release all camera resources properly on shutdown
6. THE system SHALL handle pyautogui exceptions without crashing

### Requirement 12: Calibration System

**User Story:** As a user, I want to calibrate the joystick center position, so that movement detection is accurate for my hand positioning and camera setup.

#### Acceptance Criteria

1. WHEN user presses 'C' key THEN the system SHALL enter calibration mode
2. WHEN in calibration mode THEN the system SHALL collect left hand index finger positions for 10 consecutive frames
3. WHEN 10 frames are collected THEN the system SHALL calculate average position as new center
4. THE system SHALL clear direction buffer after successful calibration
5. THE system SHALL provide visual feedback during calibration process
6. THE calibrated center SHALL persist for the entire session until recalibration

### Requirement 13: Resource Management and Cleanup

**User Story:** As a developer, I want proper resource management throughout the system lifecycle, so that camera devices and system resources are not leaked or left in inconsistent states.

#### Acceptance Criteria

1. WHEN the system starts THEN it SHALL initialize camera and verify availability
2. WHEN the system is running THEN it SHALL maintain exclusive camera access
3. WHEN user quits (Q key) THEN the system SHALL release camera resources before exit
4. THE system SHALL close all OpenCV windows on shutdown
5. THE system SHALL handle interruption signals gracefully with resource cleanup
6. WHEN components are destroyed THEN they SHALL not leave background processes or locked resources

### Requirement 14: Functional Preservation During Modularization

**User Story:** As a user, I want all current system functionality maintained exactly, so that the modularization does not break any existing combat detection or input features.

#### Acceptance Criteria

1. THE modularized system SHALL detect identical gestures as the monolithic system
2. THE modularized system SHALL execute identical combo sequences with same timing requirements  
3. THE modularized system SHALL maintain identical cooldown periods and intent generation behavior
4. THE modularized system SHALL produce identical HUD display and status information
5. THE modularized system SHALL perform identically under all error conditions and recovery scenarios
6. WHEN comparing before and after THEN user experience SHALL be indistinguishable

### Requirement 15: Component Interface Contracts

**User Story:** As a developer, I want well-defined interfaces between components, so that I can understand component responsibilities and modify components independently.

#### Acceptance Criteria

1. THE Input_System SHALL expose process_hands(), get_joystick_direction(), detect_right_hand_gesture(), and get_current_state() methods
2. THE Execution_Engine SHALL expose resolve_inputs(), check_combo_with_timing(), and validate_combo_timing() methods
3. THE Orchestrator SHALL coordinate components through defined interfaces without accessing internal state
4. WHEN components communicate THEN they SHALL use only documented interface methods
5. THE Configuration_Store SHALL expose constants as importable module attributes
6. WHEN interfaces are used correctly THEN component internal implementation SHALL be changeable without affecting other components
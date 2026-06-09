"""
Checkpoint 3: Comprehensive test for config.py and input_system.py integration

This test verifies:
1. Config constants are properly imported and used
2. Gesture detection with mock MediaPipe data
3. Intent generation with 150ms stability threshold
4. Stream insertion with cooldown enforcement
5. Integration between config and input_system modules
"""

import time
from collections import deque

# Import modules
import config
import input_system

# Mock MediaPipe classes
class MockLandmark:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class MockHandLandmarks:
    def __init__(self, landmarks):
        self.landmark = landmarks

class MockClassification:
    def __init__(self, label):
        self.label = label

class MockHandInfo:
    def __init__(self, label):
        self.classification = [MockClassification(label)]

class MockHandResults:
    def __init__(self, landmarks_list=None, handedness_list=None):
        self.multi_hand_landmarks = landmarks_list
        self.multi_handedness = handedness_list


def test_config_constants():
    """Test that config.py constants are defined and accessible"""
    print("=" * 60)
    print("TEST 1: Config Constants")
    print("=" * 60)
    
    # Check timing constants
    assert hasattr(config, 'DEAD_ZONE'), "DEAD_ZONE not defined"
    assert hasattr(config, 'GESTURE_STABILITY_THRESHOLD'), "GESTURE_STABILITY_THRESHOLD not defined"
    assert hasattr(config, 'PUNCH_COOLDOWN'), "PUNCH_COOLDOWN not defined"
    assert hasattr(config, 'KICK_COOLDOWN'), "KICK_COOLDOWN not defined"
    assert hasattr(config, 'COMBO_LOCK_DURATION'), "COMBO_LOCK_DURATION not defined"
    assert hasattr(config, 'INTENT_TIMEOUT'), "INTENT_TIMEOUT not defined"
    
    print(f"  DEAD_ZONE: {config.DEAD_ZONE}")
    print(f"  GESTURE_STABILITY_THRESHOLD: {config.GESTURE_STABILITY_THRESHOLD}s")
    print(f"  PUNCH_COOLDOWN: {config.PUNCH_COOLDOWN}s")
    print(f"  KICK_COOLDOWN: {config.KICK_COOLDOWN}s")
    print(f"  COMBO_LOCK_DURATION: {config.COMBO_LOCK_DURATION}s")
    print(f"  INTENT_TIMEOUT: {config.INTENT_TIMEOUT}s")
    
    # Check combo definitions
    assert hasattr(config, 'COMBO_DEFINITIONS'), "COMBO_DEFINITIONS not defined"
    assert len(config.COMBO_DEFINITIONS) > 0, "COMBO_DEFINITIONS is empty"
    
    print(f"\n  Combo patterns defined: {len(config.COMBO_DEFINITIONS)}")
    for name, pattern in config.COMBO_DEFINITIONS:
        print(f"    {name}: {' -> '.join(pattern)}")
    
    print("\n✓ All config constants properly defined and accessible")
    print()


def test_gesture_detection_with_mock_data():
    """Test gesture detection using mock MediaPipe hand landmarks"""
    print("=" * 60)
    print("TEST 2: Gesture Detection with Mock Data")
    print("=" * 60)
    
    # Test PUNCH detection (fist - all fingers folded)
    print("\n  Testing PUNCH gesture (fist)...")
    fist_landmarks = []
    for i in range(21):
        if i in [8, 12, 16, 20]:  # Tips below PIPs
            fist_landmarks.append(MockLandmark(0.5, 0.7))
        elif i in [6, 10, 14, 18]:  # PIPs
            fist_landmarks.append(MockLandmark(0.5, 0.5))
        else:
            fist_landmarks.append(MockLandmark(0.5, 0.5))
    
    hand_landmarks = MockHandLandmarks(fist_landmarks)
    hand_results = MockHandResults([hand_landmarks], [MockHandInfo("Right")])
    
    input_stream = deque(maxlen=20)
    current_time = time.time()
    
    # Process multiple frames to fill buffer
    for i in range(5):
        state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
        current_time += 0.01
    
    assert state['detected_gesture'] == "PUNCH", f"Expected PUNCH, got {state['detected_gesture']}"
    print(f"    ✓ Detected: {state['detected_gesture']}")
    
    # Test KICK detection (open palm - all fingers extended)
    print("\n  Testing KICK gesture (open palm)...")
    palm_landmarks = []
    for i in range(21):
        if i in [8, 12, 16, 20]:  # Tips above PIPs
            palm_landmarks.append(MockLandmark(0.5, 0.3))
        elif i in [6, 10, 14, 18]:  # PIPs
            palm_landmarks.append(MockLandmark(0.5, 0.5))
        else:
            palm_landmarks.append(MockLandmark(0.5, 0.5))
    
    hand_landmarks = MockHandLandmarks(palm_landmarks)
    hand_results = MockHandResults([hand_landmarks], [MockHandInfo("Right")])
    
    # Clear buffers and reset
    input_system.gesture_buffer.clear()
    input_system.reset_intent()
    input_stream = deque(maxlen=20)
    current_time = time.time()
    
    # Process multiple frames to fill buffer
    for i in range(5):
        state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
        current_time += 0.01
    
    assert state['detected_gesture'] == "KICK", f"Expected KICK, got {state['detected_gesture']}"
    print(f"    ✓ Detected: {state['detected_gesture']}")
    
    print("\n✓ Gesture detection works correctly with mock MediaPipe data")
    print()


def test_intent_generation_with_stability():
    """Test intent generation respects 150ms stability threshold"""
    print("=" * 60)
    print("TEST 3: Intent Generation with Stability Threshold")
    print("=" * 60)
    
    # Create PUNCH gesture
    fist_landmarks = []
    for i in range(21):
        if i in [8, 12, 16, 20]:
            fist_landmarks.append(MockLandmark(0.5, 0.7))
        elif i in [6, 10, 14, 18]:
            fist_landmarks.append(MockLandmark(0.5, 0.5))
        else:
            fist_landmarks.append(MockLandmark(0.5, 0.5))
    
    hand_landmarks = MockHandLandmarks(fist_landmarks)
    hand_results = MockHandResults([hand_landmarks], [MockHandInfo("Right")])
    
    # Clear state
    input_system.gesture_buffer.clear()
    input_system.reset_intent()
    input_stream = deque(maxlen=20)
    
    base_time = time.time()
    
    print(f"\n  Stability threshold: {config.GESTURE_STABILITY_THRESHOLD}s ({config.GESTURE_STABILITY_THRESHOLD * 1000}ms)")
    
    # Process frames - fill gesture buffer first (5 frames)
    print("\n  Filling gesture buffer (5 frames)...")
    for i in range(5):
        current_time = base_time + (i * 0.03)  # 30ms per frame
        state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
        print(f"    Frame {i+1}: gesture={state['current_gesture']}, intent={state['current_intent']}")
    
    # Gesture should be stable but intent not yet generated (not enough time)
    assert state['current_gesture'] == "PUNCH", "Gesture should be stable"
    assert state['current_intent'] == "NONE", "Intent should not be generated yet (< 150ms)"
    
    # Continue processing to reach stability threshold
    print(f"\n  Continuing to reach {config.GESTURE_STABILITY_THRESHOLD * 1000}ms stability...")
    for i in range(5, 10):
        current_time = base_time + (i * 0.03)
        state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
        print(f"    Frame {i+1}: gesture={state['current_gesture']}, intent={state['current_intent']}, time={i*30}ms")
    
    # After 300ms (10 frames * 30ms), intent should be generated
    assert state['current_intent'] == "PUNCH", f"Intent should be PUNCH after {10*30}ms, got {state['current_intent']}"
    
    print(f"\n✓ Intent generation correctly enforces {config.GESTURE_STABILITY_THRESHOLD * 1000}ms stability threshold")
    print()


def test_stream_insertion_with_cooldowns():
    """Test input stream insertion with cooldown enforcement"""
    print("=" * 60)
    print("TEST 4: Stream Insertion with Cooldown Enforcement")
    print("=" * 60)
    
    # Create PUNCH gesture
    fist_landmarks = []
    for i in range(21):
        if i in [8, 12, 16, 20]:
            fist_landmarks.append(MockLandmark(0.5, 0.7))
        elif i in [6, 10, 14, 18]:
            fist_landmarks.append(MockLandmark(0.5, 0.5))
        else:
            fist_landmarks.append(MockLandmark(0.5, 0.5))
    
    hand_landmarks = MockHandLandmarks(fist_landmarks)
    hand_results = MockHandResults([hand_landmarks], [MockHandInfo("Right")])
    
    # Clear state
    input_system.gesture_buffer.clear()
    input_system.reset_intent()
    input_system.last_punch_time = 0.0
    input_system.last_kick_time = 0.0
    input_stream = deque(maxlen=20)
    
    base_time = 1000.0  # Use fixed time for predictability
    
    print(f"\n  PUNCH cooldown: {config.PUNCH_COOLDOWN}s ({config.PUNCH_COOLDOWN * 1000}ms)")
    
    # Process frames to generate stable gesture and intent
    print("\n  Generating first PUNCH intent...")
    for i in range(10):
        current_time = base_time + (i * 0.03)
        state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
    
    initial_stream_length = len(input_stream)
    print(f"    Events in stream after first intent: {initial_stream_length}")
    assert initial_stream_length > 0, "Stream should have at least one event"
    
    # Try to generate another PUNCH immediately (should be blocked by cooldown)
    print("\n  Attempting second PUNCH immediately (should be blocked)...")
    current_time = base_time + 0.30
    state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
    
    assert len(input_stream) == initial_stream_length, "No new events should be added (cooldown active)"
    print(f"    ✓ Blocked by cooldown - stream length unchanged: {len(input_stream)}")
    
    # Wait for cooldown to expire and try again
    print(f"\n  Waiting for cooldown to expire ({config.PUNCH_COOLDOWN}s)...")
    current_time = base_time + config.PUNCH_COOLDOWN + 0.1  # Add 100ms buffer
    
    # Continue processing to generate new intent
    for i in range(5):
        state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
        current_time += 0.03
    
    assert len(input_stream) > initial_stream_length, "New event should be added after cooldown expires"
    print(f"    ✓ Cooldown expired - new event added, stream length: {len(input_stream)}")
    
    print(f"\n✓ Stream insertion correctly enforces {config.PUNCH_COOLDOWN * 1000}ms cooldown")
    print()


def test_config_input_system_integration():
    """Test overall integration between config.py and input_system.py"""
    print("=" * 60)
    print("TEST 5: Config and Input System Integration")
    print("=" * 60)
    
    print("\n  Verifying input_system uses config constants...")
    
    # Check that input_system imports from config
    assert input_system.GESTURE_STABILITY_THRESHOLD == config.GESTURE_STABILITY_THRESHOLD
    assert input_system.INTENT_TIMEOUT == config.INTENT_TIMEOUT
    assert input_system.DEAD_ZONE == config.DEAD_ZONE
    
    print(f"    ✓ GESTURE_STABILITY_THRESHOLD: {input_system.GESTURE_STABILITY_THRESHOLD}s")
    print(f"    ✓ INTENT_TIMEOUT: {input_system.INTENT_TIMEOUT}s")
    print(f"    ✓ DEAD_ZONE: {input_system.DEAD_ZONE} pixels")
    
    print("\n  Verifying apply_cooldowns_and_insert() uses config cooldowns...")
    
    # Create test scenario
    input_stream = deque(maxlen=20)
    base_time = 2000.0
    
    # Test PUNCH cooldown
    input_system.last_punch_time = 0.0
    pending = input_system.apply_cooldowns_and_insert(
        "PUNCH", base_time, input_stream, 
        config.PUNCH_COOLDOWN, config.KICK_COOLDOWN
    )
    assert pending == "PUNCH", "First PUNCH should be inserted"
    
    # Try immediate second PUNCH
    pending = input_system.apply_cooldowns_and_insert(
        "PUNCH", base_time + 0.1, input_stream,
        config.PUNCH_COOLDOWN, config.KICK_COOLDOWN
    )
    assert pending is None, "Second PUNCH should be blocked"
    
    # Try after cooldown
    pending = input_system.apply_cooldowns_and_insert(
        "PUNCH", base_time + config.PUNCH_COOLDOWN + 0.1, input_stream,
        config.PUNCH_COOLDOWN, config.KICK_COOLDOWN
    )
    assert pending == "PUNCH", "PUNCH after cooldown should be inserted"
    
    print(f"    ✓ PUNCH_COOLDOWN ({config.PUNCH_COOLDOWN}s) correctly enforced")
    
    # Test KICK cooldown
    input_system.last_kick_time = 0.0
    input_stream.clear()
    
    pending = input_system.apply_cooldowns_and_insert(
        "KICK", base_time, input_stream,
        config.PUNCH_COOLDOWN, config.KICK_COOLDOWN
    )
    assert pending == "KICK", "First KICK should be inserted"
    
    pending = input_system.apply_cooldowns_and_insert(
        "KICK", base_time + 0.1, input_stream,
        config.PUNCH_COOLDOWN, config.KICK_COOLDOWN
    )
    assert pending is None, "Second KICK should be blocked"
    
    print(f"    ✓ KICK_COOLDOWN ({config.KICK_COOLDOWN}s) correctly enforced")
    
    print("\n✓ Config and input_system integration verified")
    print()


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("CHECKPOINT 3: CONFIG.PY AND INPUT_SYSTEM.PY VERIFICATION")
    print("=" * 60)
    print()
    
    try:
        test_config_constants()
        test_gesture_detection_with_mock_data()
        test_intent_generation_with_stability()
        test_stream_insertion_with_cooldowns()
        test_config_input_system_integration()
        
        print("=" * 60)
        print("CHECKPOINT 3 PASSED ✓")
        print("=" * 60)
        print("\nSUMMARY:")
        print("  ✓ Config constants properly defined and accessible")
        print("  ✓ Gesture detection works with mock MediaPipe data")
        print("  ✓ Intent generation enforces 150ms stability threshold")
        print("  ✓ Stream insertion enforces cooldown periods")
        print("  ✓ Config and input_system integration verified")
        print("\nconfig.py and input_system.py are working correctly together!")
        print()
        
    except AssertionError as e:
        print(f"\n✗ CHECKPOINT 3 FAILED: {e}\n")
        import sys
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        import sys
        sys.exit(1)

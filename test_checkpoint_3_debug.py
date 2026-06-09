"""
Debug test for checkpoint 3 cooldown issue
"""

import time
from collections import deque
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


def test_cooldown_detailed():
    """Detailed test of cooldown with precise timing"""
    print("=" * 80)
    print("DETAILED COOLDOWN TEST")
    print("=" * 80)
    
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
    
    base_time = 100.0
    current_time = base_time
    
    print(f"\nPUNCH_COOLDOWN: {config.PUNCH_COOLDOWN}s")
    print(f"GESTURE_STABILITY_THRESHOLD: {config.GESTURE_STABILITY_THRESHOLD}s")
    print(f"\nStarting at time: {base_time}")
    
    # Process frames until first event is inserted
    print("\n--- PHASE 1: Generating first PUNCH ---")
    frame = 0
    first_insert_time = None
    
    while len(input_stream) == 0 and frame < 20:
        state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
        print(f"Frame {frame:2d} (t={current_time:.3f}): " + 
              f"gesture={state['current_gesture']:5s} " +
              f"intent={state['current_intent']:5s} " +
              f"stream_len={len(input_stream)}")
        
        if len(input_stream) > 0 and first_insert_time is None:
            first_insert_time = current_time
            print(f"  >>> FIRST EVENT INSERTED at t={first_insert_time:.3f}")
            print(f"  >>> last_punch_time now: {input_system.last_punch_time:.3f}")
        
        current_time += 0.03
        frame += 1
    
    assert len(input_stream) == 1, f"Should have 1 event, got {len(input_stream)}"
    print(f"\nFirst event inserted at t={first_insert_time:.3f}")
    print(f"last_punch_time = {input_system.last_punch_time:.3f}")
    
    # Try immediately (should be blocked)
    print(f"\n--- PHASE 2: Try immediately (should block) ---")
    current_time = first_insert_time + 0.1
    time_since_punch = current_time - input_system.last_punch_time
    print(f"Current time: {current_time:.3f}")
    print(f"Time since last punch: {time_since_punch:.3f}s (need > {config.PUNCH_COOLDOWN}s)")
    
    state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
    print(f"Stream length: {len(input_stream)} (should still be 1)")
    assert len(input_stream) == 1, "Should be blocked by cooldown"
    
    # Wait for cooldown to expire
    print(f"\n--- PHASE 3: After cooldown expires ---")
    current_time = first_insert_time + config.PUNCH_COOLDOWN + 0.05
    time_since_punch = current_time - input_system.last_punch_time
    print(f"Current time: {current_time:.3f}")
    print(f"Time since last punch: {time_since_punch:.3f}s (need > {config.PUNCH_COOLDOWN}s)")
    print(f"Cooldown expired: {time_since_punch > config.PUNCH_COOLDOWN}")
    
    state = input_system.process_hands(hand_results, current_time, input_stream, 640, 480)
    print(f"After process_hands:")
    print(f"  current_intent: {state['current_intent']}")
    print(f"  Stream length: {len(input_stream)} (should be 2)")
    print(f"  last_punch_time: {input_system.last_punch_time:.3f}")
    
    if len(input_stream) == 2:
        print("\n✓ TEST PASSED: Second event inserted after cooldown")
    else:
        print(f"\n✗ TEST FAILED: Expected 2 events, got {len(input_stream)}")
        print(f"\nDEBUG INFO:")
        print(f"  current_gesture: {state['current_gesture']}")
        print(f"  current_intent: {state['current_intent']}")
        print(f"  gesture_stable_time: {input_system.gesture_stable_time:.3f}")
        print(f"  intent_timestamp: {input_system.intent_timestamp:.3f}")


if __name__ == "__main__":
    test_cooldown_detailed()

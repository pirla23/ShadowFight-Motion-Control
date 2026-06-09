# Test for process_hands() function
import time
from collections import deque

# Mock MediaPipe results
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

# Import input_system module
import input_system

def test_no_hands_detected():
    """Test process_hands when no hands are detected"""
    print("Test 1: No hands detected")
    
    # Create empty results
    hand_results = MockHandResults(None, None)
    current_time = time.time()
    input_stream = deque(maxlen=20)
    w, h = 640, 480
    
    # Process hands
    state = input_system.process_hands(hand_results, current_time, input_stream, w, h)
    
    # Verify state
    assert state['stable_direction'] == "CENTER", "Direction should be CENTER with no hands"
    assert state['current_tip_x'] is None, "Tip X should be None with no hands"
    assert state['current_tip_y'] is None, "Tip Y should be None with no hands"
    assert state['detected_gesture'] == "NONE", "Gesture should be NONE with no hands"
    assert state['right_hand_found'] == False, "Right hand should not be found"
    
    print("✓ Test 1 passed\n")

def test_right_hand_fist_detection():
    """Test process_hands with right hand making a fist (PUNCH)"""
    print("Test 2: Right hand fist detection")
    
    # Create fist landmarks (all fingers folded - tips below PIPs)
    landmarks = []
    for i in range(21):
        if i in [8, 12, 16, 20]:  # Finger tips - below PIPs
            landmarks.append(MockLandmark(0.5, 0.7))
        elif i in [6, 10, 14, 18]:  # PIPs
            landmarks.append(MockLandmark(0.5, 0.5))
        else:
            landmarks.append(MockLandmark(0.5, 0.5))
    
    hand_landmarks = MockHandLandmarks(landmarks)
    hand_results = MockHandResults([hand_landmarks], [MockHandInfo("Right")])
    
    current_time = time.time()
    input_stream = deque(maxlen=20)
    w, h = 640, 480
    
    # Process hands multiple times to fill gesture buffer
    for _ in range(5):
        state = input_system.process_hands(hand_results, current_time, input_stream, w, h)
        time.sleep(0.01)
        current_time += 0.01
    
    # Verify detection
    assert state['detected_gesture'] == "PUNCH", f"Expected PUNCH, got {state['detected_gesture']}"
    assert state['right_hand_found'] == True, "Right hand should be found"
    
    print(f"✓ Test 2 passed - Detected gesture: {state['detected_gesture']}\n")

def test_right_hand_open_palm_detection():
    """Test process_hands with right hand making open palm (KICK)"""
    print("Test 3: Right hand open palm detection")
    
    # Create open palm landmarks (all fingers extended - tips above PIPs)
    landmarks = []
    for i in range(21):
        if i in [8, 12, 16, 20]:  # Finger tips - above PIPs
            landmarks.append(MockLandmark(0.5, 0.3))
        elif i in [6, 10, 14, 18]:  # PIPs
            landmarks.append(MockLandmark(0.5, 0.5))
        else:
            landmarks.append(MockLandmark(0.5, 0.5))
    
    hand_landmarks = MockHandLandmarks(landmarks)
    hand_results = MockHandResults([hand_landmarks], [MockHandInfo("Right")])
    
    current_time = time.time()
    input_stream = deque(maxlen=20)
    w, h = 640, 480
    
    # Process hands multiple times to fill gesture buffer
    for _ in range(5):
        state = input_system.process_hands(hand_results, current_time, input_stream, w, h)
        time.sleep(0.01)
        current_time += 0.01
    
    # Verify detection
    assert state['detected_gesture'] == "KICK", f"Expected KICK, got {state['detected_gesture']}"
    assert state['right_hand_found'] == True, "Right hand should be found"
    
    print(f"✓ Test 3 passed - Detected gesture: {state['detected_gesture']}\n")

def test_left_hand_joystick():
    """Test process_hands with left hand for joystick direction"""
    print("Test 4: Left hand joystick processing")
    
    # Set calibrated center first
    input_system.set_center(320, 240)
    
    # Create left hand landmarks with index finger at specific position (right of center)
    landmarks = []
    for i in range(21):
        if i == 8:  # Index finger tip - to the right of center
            landmarks.append(MockLandmark(0.6, 0.5))  # 60% across screen (right of 50% center)
        else:
            landmarks.append(MockLandmark(0.5, 0.5))
    
    hand_landmarks = MockHandLandmarks(landmarks)
    hand_results = MockHandResults([hand_landmarks], [MockHandInfo("Left")])
    
    current_time = time.time()
    input_stream = deque(maxlen=20)
    w, h = 640, 480
    
    # Process hands multiple times to fill direction buffer
    for _ in range(3):
        state = input_system.process_hands(hand_results, current_time, input_stream, w, h)
    
    # Verify joystick detection
    assert state['current_tip_x'] is not None, "Tip X should be set with left hand"
    assert state['current_tip_y'] is not None, "Tip Y should be set with left hand"
    print(f"  Detected direction: {state['stable_direction']}")
    print(f"  Tip position: ({state['current_tip_x']}, {state['current_tip_y']})")
    print("✓ Test 4 passed\n")

def test_hand_loss_recovery():
    """Test that buffers clear and intent resets on hand loss"""
    print("Test 5: Hand loss recovery")
    
    # First, detect a gesture
    landmarks = []
    for i in range(21):
        if i in [8, 12, 16, 20]:  # Fist
            landmarks.append(MockLandmark(0.5, 0.7))
        elif i in [6, 10, 14, 18]:
            landmarks.append(MockLandmark(0.5, 0.5))
        else:
            landmarks.append(MockLandmark(0.5, 0.5))
    
    hand_landmarks = MockHandLandmarks(landmarks)
    hand_results = MockHandResults([hand_landmarks], [MockHandInfo("Right")])
    
    current_time = time.time()
    input_stream = deque(maxlen=20)
    w, h = 640, 480
    
    # Process with hand present
    for _ in range(5):
        state = input_system.process_hands(hand_results, current_time, input_stream, w, h)
        current_time += 0.05
    
    assert state['right_hand_found'] == True, "Right hand should be detected"
    
    # Now lose the hand
    no_hand_results = MockHandResults(None, None)
    state = input_system.process_hands(no_hand_results, current_time, input_stream, w, h)
    
    # Verify buffers cleared
    assert state['right_hand_found'] == False, "Right hand should be lost"
    assert state['detected_gesture'] == "NONE", "Gesture should reset to NONE"
    
    print("✓ Test 5 passed - Hand loss handled correctly\n")

if __name__ == "__main__":
    print("="*50)
    print("Testing process_hands() function")
    print("="*50 + "\n")
    
    try:
        test_no_hands_detected()
        test_right_hand_fist_detection()
        test_right_hand_open_palm_detection()
        test_left_hand_joystick()
        test_hand_loss_recovery()
        
        print("="*50)
        print("All tests passed!")
        print("="*50)
    except AssertionError as e:
        print(f"❌ Test failed: {e}")
    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()

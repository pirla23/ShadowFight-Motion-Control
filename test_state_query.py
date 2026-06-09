"""
Test script for state query functions in input_system.py
Tests get_current_state(), get_joystick_direction(), and set_center()
"""

import sys
import time
from collections import deque

# Import input_system module
import input_system

def test_get_current_state():
    """Test get_current_state() function"""
    print("=" * 60)
    print("TEST 1: get_current_state()")
    print("=" * 60)
    
    # Get initial state
    state = input_system.get_current_state()
    
    print(f"Initial state:")
    print(f"  current_gesture: {state['current_gesture']}")
    print(f"  current_intent: {state['current_intent']}")
    print(f"  intent_timestamp: {state['intent_timestamp']}")
    print(f"  right_hand_found: {state['right_hand_found']}")
    print(f"  gesture_stable_time: {state['gesture_stable_time']}")
    
    # Verify state structure
    assert 'current_gesture' in state, "Missing current_gesture"
    assert 'current_intent' in state, "Missing current_intent"
    assert 'intent_timestamp' in state, "Missing intent_timestamp"
    assert 'right_hand_found' in state, "Missing right_hand_found"
    assert 'gesture_stable_time' in state, "Missing gesture_stable_time"
    
    # Verify initial values
    assert state['current_gesture'] == "NONE", f"Expected NONE, got {state['current_gesture']}"
    assert state['current_intent'] == "NONE", f"Expected NONE, got {state['current_intent']}"
    
    print("✓ get_current_state() returns correct structure and initial values")
    print()

def test_get_joystick_direction():
    """Test get_joystick_direction() function"""
    print("=" * 60)
    print("TEST 2: get_joystick_direction()")
    print("=" * 60)
    
    # Get initial direction (should be CENTER when buffer is empty)
    direction = input_system.get_joystick_direction()
    print(f"Initial direction (empty buffer): {direction}")
    assert direction == "CENTER", f"Expected CENTER, got {direction}"
    
    # Add some directions to the buffer and test
    input_system.direction_buffer.append("UP")
    input_system.direction_buffer.append("UP")
    input_system.direction_buffer.append("RIGHT")
    
    direction = input_system.get_joystick_direction()
    print(f"Direction after adding UP, UP, RIGHT: {direction}")
    assert direction == "UP", f"Expected UP (majority), got {direction}"
    
    print("✓ get_joystick_direction() returns correct stable direction")
    print()

def test_set_center():
    """Test set_center() function"""
    print("=" * 60)
    print("TEST 3: set_center()")
    print("=" * 60)
    
    # Set center coordinates
    test_x = 320
    test_y = 240
    
    print(f"Setting center to ({test_x}, {test_y})")
    input_system.set_center(test_x, test_y)
    
    # Verify center was set
    center_x, center_y = input_system.get_center()
    print(f"Retrieved center: ({center_x}, {center_y})")
    
    assert center_x == test_x, f"Expected center_x={test_x}, got {center_x}"
    assert center_y == test_y, f"Expected center_y={test_y}, got {center_y}"
    
    # Verify direction buffer was cleared
    assert len(input_system.direction_buffer) == 0, "Direction buffer should be cleared"
    
    print("✓ set_center() correctly sets center and clears direction buffer")
    print()

def test_integration():
    """Test integration of state query functions"""
    print("=" * 60)
    print("TEST 4: Integration Test")
    print("=" * 60)
    
    # Set up a calibrated center
    input_system.set_center(320, 240)
    
    # Simulate some gesture buffer activity
    input_system.gesture_buffer.append("PUNCH")
    input_system.gesture_buffer.append("PUNCH")
    input_system.gesture_buffer.append("PUNCH")
    
    # Get state
    state = input_system.get_current_state()
    print(f"State after 3 PUNCH gestures:")
    print(f"  current_gesture: {state['current_gesture']}")
    
    # Should have stable PUNCH gesture (3 votes)
    assert state['current_gesture'] == "PUNCH", f"Expected PUNCH, got {state['current_gesture']}"
    
    # Simulate direction buffer
    input_system.direction_buffer.append("LEFT")
    input_system.direction_buffer.append("LEFT")
    input_system.direction_buffer.append("DOWN_LEFT")
    
    direction = input_system.get_joystick_direction()
    print(f"Direction after LEFT, LEFT, DOWN_LEFT: {direction}")
    assert direction == "LEFT", f"Expected LEFT (majority), got {direction}"
    
    print("✓ Integration test passed - all functions work together")
    print()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("TESTING STATE QUERY FUNCTIONS")
    print("=" * 60)
    print()
    
    try:
        test_get_current_state()
        test_get_joystick_direction()
        test_set_center()
        test_integration()
        
        print("=" * 60)
        print("ALL TESTS PASSED ✓")
        print("=" * 60)
        print()
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)

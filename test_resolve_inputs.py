"""
Test for Task 4.3: Verify resolve_inputs() function moved to engine.py
"""
import time
from collections import deque
import sys
from unittest.mock import MagicMock

# Mock pyautogui since it's not needed for this test
sys.modules['pyautogui'] = MagicMock()

import engine

def test_resolve_inputs_exists():
    """Test that resolve_inputs() function exists in engine module"""
    assert hasattr(engine, 'resolve_inputs'), "resolve_inputs() not found in engine module"
    print("✓ resolve_inputs() function exists in engine module")

def test_resolve_inputs_signature():
    """Test that resolve_inputs() has correct signature"""
    import inspect
    sig = inspect.signature(engine.resolve_inputs)
    params = list(sig.parameters.keys())
    assert params == ['stream', 'current_time', 'combo_locked'], \
        f"Expected parameters ['stream', 'current_time', 'combo_locked'], got {params}"
    print(f"✓ resolve_inputs() has correct signature: {params}")

def test_resolve_inputs_with_empty_stream():
    """Test resolve_inputs() with empty input stream"""
    test_stream = deque(maxlen=20)
    current_time = time.time()
    
    # Test with no combo lock
    action_executed, lock_time, combo_name = engine.resolve_inputs(
        test_stream, 
        current_time, 
        False  # no combo lock
    )
    
    assert action_executed == False, "Expected no action with empty stream"
    assert combo_name is None, "Expected no combo with empty stream"
    print("✓ resolve_inputs() correctly handles empty stream")

def test_resolve_inputs_with_combo_lock():
    """Test that combo lock blocks execution"""
    test_stream = deque(maxlen=20)
    test_stream.append({'type': 'PUNCH', 'timestamp': time.time(), 'consumed': False})
    
    current_time = time.time()
    
    # Test with active combo lock
    action_executed, lock_time, combo_name = engine.resolve_inputs(
        test_stream,
        current_time,
        True  # combo lock active
    )
    
    assert action_executed == False, "Expected no action when combo locked"
    assert combo_name is None, "Expected no combo when locked"
    print("✓ resolve_inputs() correctly enforces combo lock")

def test_resolve_inputs_preserves_logic():
    """Test that resolve_inputs() returns correct tuple structure"""
    test_stream = deque(maxlen=20)
    current_time = time.time()
    
    result = engine.resolve_inputs(test_stream, current_time, False)
    
    # Verify return structure
    assert isinstance(result, tuple), "Expected tuple return type"
    assert len(result) == 3, f"Expected 3-element tuple, got {len(result)}"
    
    action_executed, lock_time, combo_name = result
    assert isinstance(action_executed, bool), "First element should be bool"
    assert isinstance(lock_time, (int, float)), "Second element should be numeric"
    assert combo_name is None or isinstance(combo_name, str), "Third element should be None or string"
    
    print("✓ resolve_inputs() returns correct tuple structure (bool, float, str|None)")

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Task 4.3: Testing resolve_inputs() in engine.py")
    print("="*60 + "\n")
    
    try:
        test_resolve_inputs_exists()
        test_resolve_inputs_signature()
        test_resolve_inputs_with_empty_stream()
        test_resolve_inputs_with_combo_lock()
        test_resolve_inputs_preserves_logic()
        
        print("\n" + "="*60)
        print("✅ All tests passed! resolve_inputs() successfully moved to engine.py")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}\n")
        raise
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        raise

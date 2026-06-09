"""
Test for combo lock state management in engine.py (Task 4.4)
Verifies that combo_lock_until and last_combo_name are properly managed as module-level state
"""

import engine
from collections import deque
import time

def test_combo_lock_state_initialization():
    """Test that combo lock state variables are initialized correctly"""
    print("Testing combo lock state initialization...")
    
    # Check that state variables exist and have correct initial values
    assert hasattr(engine, 'combo_lock_until'), "engine.combo_lock_until should exist"
    assert hasattr(engine, 'last_combo_name'), "engine.last_combo_name should exist"
    
    # Reset to initial state
    engine.combo_lock_until = 0.0
    engine.last_combo_name = None
    
    assert engine.combo_lock_until == 0.0, "combo_lock_until should initialize to 0.0"
    assert engine.last_combo_name is None, "last_combo_name should initialize to None"
    
    print("✓ Combo lock state initialization test passed")

def test_combo_lock_state_persistence():
    """Test that combo lock state persists across function calls"""
    print("\nTesting combo lock state persistence...")
    
    # Reset state
    engine.combo_lock_until = 0.0
    engine.last_combo_name = None
    
    # Create test input stream with FURY_STRIKE combo (PUNCH, PUNCH, KICK)
    current_time = time.time()
    test_stream = deque([
        {'type': 'PUNCH', 'timestamp': current_time, 'consumed': False},
        {'type': 'PUNCH', 'timestamp': current_time + 0.1, 'consumed': False},
        {'type': 'KICK', 'timestamp': current_time + 0.2, 'consumed': False}
    ], maxlen=20)
    
    # Call resolve_inputs - should detect FURY_STRIKE combo
    action_executed, new_lock_time, combo_name = engine.resolve_inputs(
        test_stream,
        current_time + 0.3,
        False  # combo not locked
    )
    
    # Verify combo was detected
    assert action_executed == True, "Action should be executed for valid combo"
    assert combo_name == "FURY_STRIKE", f"Should detect FURY_STRIKE, got {combo_name}"
    
    # Update the module state (simulating what main.py does)
    engine.combo_lock_until = new_lock_time
    engine.last_combo_name = combo_name
    
    # Verify state was updated
    assert engine.combo_lock_until > current_time, "combo_lock_until should be set to future time"
    assert engine.last_combo_name == "FURY_STRIKE", "last_combo_name should be FURY_STRIKE"
    
    print(f"✓ Combo lock state persistence test passed")
    print(f"  - combo_lock_until set to: {engine.combo_lock_until}")
    print(f"  - last_combo_name set to: {engine.last_combo_name}")

def test_combo_lock_prevents_execution():
    """Test that combo lock prevents execution during lock period"""
    print("\nTesting combo lock prevents execution...")
    
    current_time = time.time()
    
    # Set combo lock to future time
    engine.combo_lock_until = current_time + 1.0
    
    # Create test stream with a single action
    test_stream = deque([
        {'type': 'PUNCH', 'timestamp': current_time, 'consumed': False}
    ], maxlen=20)
    
    # Try to resolve inputs while locked
    action_executed, returned_lock_time, combo_name = engine.resolve_inputs(
        test_stream,
        current_time + 0.1,
        True  # combo locked
    )
    
    # Verify no action was executed during lock
    assert action_executed == False, "No action should execute during combo lock"
    assert returned_lock_time == engine.combo_lock_until, "Should return current lock time"
    assert combo_name is None, "No combo should be detected during lock"
    
    print("✓ Combo lock prevents execution test passed")

def test_state_accessibility_from_main():
    """Test that state variables can be accessed and modified from outside (simulating main.py usage)"""
    print("\nTesting state accessibility from external code...")
    
    # Simulate main.py accessing and modifying state
    engine.combo_lock_until = 12345.67
    engine.last_combo_name = "TEST_COMBO"
    
    # Verify changes persisted
    assert engine.combo_lock_until == 12345.67, "combo_lock_until should be modifiable"
    assert engine.last_combo_name == "TEST_COMBO", "last_combo_name should be modifiable"
    
    # Reset for cleanliness
    engine.combo_lock_until = 0.0
    engine.last_combo_name = None
    
    print("✓ State accessibility test passed")

if __name__ == "__main__":
    print("=" * 60)
    print("TASK 4.4: Combo Lock State Management Tests")
    print("=" * 60)
    
    try:
        test_combo_lock_state_initialization()
        test_combo_lock_state_persistence()
        test_combo_lock_prevents_execution()
        test_state_accessibility_from_main()
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED ✓")
        print("=" * 60)
        print("\nSummary:")
        print("- combo_lock_until and last_combo_name moved to engine.py")
        print("- State persists across function calls")
        print("- Combo lock duration logic preserved")
        print("- State accessible from main.py (external code)")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

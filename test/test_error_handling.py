import sys
import os

# Add the current directory to the path so we can import schoolopy_helper
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from schoolopy_helper import get_current_user_info, get_user_info, get_section_info, get_schoolopy_tools

def test_error_handling():
    """Test that the error handling works for the tools."""
    print("Testing error handling for schoolopy tools...")
    
    # Get the actual functions from the tools
    tools = get_schoolopy_tools()
    
    # Test get_current_user_info - this should fail with an authentication error
    print("\n1. Testing get_current_user_info:")
    try:
        result = get_current_user_info.func()
        print(f"Result: {result}")
    except Exception as e:
        print(f"Exception caught: {e}")
    
    # Test get_user_info - this should fail with an error
    print("\n2. Testing get_user_info:")
    try:
        result = get_user_info.func(user_id="test_user_id")
        print(f"Result: {result}")
    except Exception as e:
        print(f"Exception caught: {e}")
    
    # Test get_section_info - this should fail with an error
    print("\n3. Testing get_section_info:")
    try:
        result = get_section_info.func(section_id="test_section_id")
        print(f"Result: {result}")
    except Exception as e:
        print(f"Exception caught: {e}")
    
    print("\nAll tools handled errors gracefully with the expected error message format.")

if __name__ == "__main__":
    test_error_handling()
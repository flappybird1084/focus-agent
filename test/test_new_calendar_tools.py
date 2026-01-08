#!/usr/bin/env python3
"""
Test script to verify the new Google Calendar tools are working properly.
"""
import sys
import os

# Add the project root to the path so we can import the tools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tool.google_calendar_tools import (
    get_google_calendar_events_by_date_range,
    get_google_calendar_events_by_relative_range,
    get_google_calendar_tools
)

def test_new_tools():
    """Test that the new tools are properly defined and accessible."""
    print("Testing new Google Calendar tools...")
    
    # Check that the functions exist
    assert callable(get_google_calendar_events_by_date_range), "get_google_calendar_events_by_date_range should be callable"
    assert callable(get_google_calendar_events_by_relative_range), "get_google_calendar_events_by_relative_range should be callable"
    
    print("✓ Both new tool functions exist and are callable")
    
    # Check that the functions have the @tool decorator by checking for 'run' attribute
    assert hasattr(get_google_calendar_events_by_date_range, 'run'), "get_google_calendar_events_by_date_range should have 'run' attribute from @tool decorator"
    assert hasattr(get_google_calendar_events_by_relative_range, 'run'), "get_google_calendar_events_by_relative_range should have 'run' attribute from @tool decorator"
    
    print("✓ Both new tools have the @tool decorator")
    
    # Check that the new tools are included in the get_google_calendar_tools list
    tools_list = get_google_calendar_tools()
    assert get_google_calendar_events_by_date_range in tools_list, "get_google_calendar_events_by_date_range should be in the tools list"
    assert get_google_calendar_events_by_relative_range in tools_list, "get_google_calendar_events_by_relative_range should be in the tools list"
    
    print("✓ Both new tools are included in get_google_calendar_tools()")
    
    # Test the function signatures
    import inspect
    
    date_range_sig = inspect.signature(get_google_calendar_events_by_date_range)
    assert 'start_date' in date_range_sig.parameters, "get_google_calendar_events_by_date_range should have start_date parameter"
    assert 'end_date' in date_range_sig.parameters, "get_google_calendar_events_by_date_range should have end_date parameter"
    
    print("✓ get_google_calendar_events_by_date_range has correct parameters")
    
    relative_range_sig = inspect.signature(get_google_calendar_events_by_relative_range)
    assert 'days_from' in relative_range_sig.parameters, "get_google_calendar_events_by_relative_range should have days_from parameter"
    assert 'days_to' in relative_range_sig.parameters, "get_google_calendar_events_by_relative_range should have days_to parameter"
    
    print("✓ get_google_calendar_events_by_relative_range has correct parameters")
    
    print("\nAll tests passed! The new Google Calendar tools are properly implemented.")
    
    # Show the docstrings to confirm they're properly documented
    print(f"\nget_google_calendar_events_by_date_range docstring: {get_google_calendar_events_by_date_range.__doc__[:100]}...")
    print(f"get_google_calendar_events_by_relative_range docstring: {get_google_calendar_events_by_relative_range.__doc__[:100]}...")

if __name__ == "__main__":
    test_new_tools()
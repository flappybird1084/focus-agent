import os
import sys
from datetime import datetime
from typing import List, Dict, Any, Callable
import traceback

# Add the current directory to the path to import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the modules but not the individual tools yet
import test_schoolopy as schoolopy_helper

# Extract the actual functions from the tool objects
def get_tool_function(tool_obj):
    """Extract the actual function from a LangChain tool object."""
    # Try different ways to access the underlying function
    if hasattr(tool_obj, 'func'):
        return tool_obj.func
    elif hasattr(tool_obj, '_run'):
        return tool_obj._run
    else:
        # If we can't extract the function, return a wrapper that calls the tool's run method
        def tool_wrapper(*args, **kwargs):
            return tool_obj.run(*args, **kwargs)
        return tool_wrapper

def run_test(test_name: str, test_func: Callable, *args, **kwargs) -> Dict[str, Any]:
    """Run a single test and return results."""
    start_time = datetime.now()
    try:
        result = test_func(*args, **kwargs)
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        return {
            'test_name': test_name,
            'status': 'PASS',
            'result': result,
            'duration': duration,
            'error': None
        }
    except Exception as e:
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        return {
            'test_name': test_name,
            'status': 'FAIL',
            'result': None,
            'duration': duration,
            'error': str(e),
            'traceback': traceback.format_exc()
        }

def run_all_tests() -> List[Dict[str, Any]]:
    """Run all getter tool tests and return results."""
    test_results = []
    
    print("Starting tests for schoolopy_helper.py getter tools...")
    
    # Get the tool functions from the schoolopy_helper module
    get_current_user_info_func = get_tool_function(schoolopy_helper.get_current_user_info)
    get_user_info_func = get_tool_function(schoolopy_helper.get_user_info)
    get_user_network_func = get_tool_function(schoolopy_helper.get_user_network)
    search_users_func = get_tool_function(schoolopy_helper.search_users)
    get_user_sections_func = get_tool_function(schoolopy_helper.get_user_sections)
    get_section_info_func = get_tool_function(schoolopy_helper.get_section_info)
    get_section_enrollments_func = get_tool_function(schoolopy_helper.get_section_enrollments)
    search_courses_func = get_tool_function(schoolopy_helper.search_courses)
    get_section_assignments_func = get_tool_function(schoolopy_helper.get_section_assignments)
    get_assignment_details_func = get_tool_function(schoolopy_helper.get_assignment_details)
    get_assignment_submissions_func = get_tool_function(schoolopy_helper.get_assignment_submissions)
    get_user_grades_func = get_tool_function(schoolopy_helper.get_user_grades)
    get_user_grades_by_section_func = get_tool_function(schoolopy_helper.get_user_grades_by_section)
    get_section_pages_func = get_tool_function(schoolopy_helper.get_section_pages)
    get_page_details_func = get_tool_function(schoolopy_helper.get_page_details)
    get_messages_func = get_tool_function(schoolopy_helper.get_messages)
    get_message_thread_func = get_tool_function(schoolopy_helper.get_message_thread)
    get_section_discussions_func = get_tool_function(schoolopy_helper.get_section_discussions)
    get_section_blog_posts_func = get_tool_function(schoolopy_helper.get_section_blog_posts)
    get_section_events_func = get_tool_function(schoolopy_helper.get_section_events)
    get_section_grading_scale_func = get_tool_function(schoolopy_helper.get_section_grading_scale)
    get_section_rubrics_func = get_tool_function(schoolopy_helper.get_section_rubrics)
    get_user_feed_func = get_tool_function(schoolopy_helper.get_user_feed)
    
    # First, get current user info to use for other tests that require user IDs
    current_user_result = run_test("get_current_user_info", get_current_user_info_func)
    test_results.append(current_user_result)
    
    # Extract user ID from current user info if successful
    current_user_id = None
    if current_user_result['status'] == 'PASS' and 'id' in current_user_result['result']:
        current_user_id = current_user_result['result']['id']
        print(f"Successfully retrieved current user ID: {current_user_id}")
    else:
        print("Could not retrieve current user ID, will use dummy values for tests requiring user ID")
    
    # Get user sections to use for section-related tests
    user_sections_result = run_test("get_user_sections (current user)", get_user_sections_func)
    test_results.append(user_sections_result)
    
    # Extract section ID from user sections if successful
    section_id_for_test = "123456" # default dummy ID
    if user_sections_result['status'] == 'PASS' and len(user_sections_result['result']) > 0:
        # Get the first section ID from the user's sections
        first_section = user_sections_result['result'][0]
        if 'id' in first_section:
            section_id_for_test = first_section['id']
            print(f"Successfully retrieved section ID: {section_id_for_test}")
        else:
            print("Could not find 'id' in the first section, using dummy ID")
    else:
        print("Could not retrieve user sections, will use dummy section ID")
    
    # Get section assignments to use for assignment-related tests
    section_assignments_result = run_test("get_section_assignments (from user)", lambda: get_section_assignments_func(section_id_for_test))
    test_results.append(section_assignments_result)
    
    # Extract assignment ID from section assignments if successful
    assignment_id_for_test = "789012"  # default dummy ID
    if section_assignments_result['status'] == 'PASS' and len(section_assignments_result['result']) > 0:
        # Get the first assignment ID from the section's assignments
        first_assignment = section_assignments_result['result'][0]
        if 'id' in first_assignment:
            assignment_id_for_test = first_assignment['id']
            print(f"Successfully retrieved assignment ID: {assignment_id_for_test}")
        else:
            print("Could not find 'id' in the first assignment, using dummy ID")
    else:
        print("Could not retrieve section assignments, will use dummy assignment ID")
    
    # Test schoolopy_helper.py tools (with example parameters where needed)
    # Note: These tests may fail if proper authentication is not set up
    # The following tests require valid IDs which we don't have, so we'll test with dummy values
    # or with the current user ID/section ID if available
    current_user_id_for_test = current_user_id or "123456"
    test_results.append(run_test("get_user_info (current user)", lambda: get_user_info_func(current_user_id_for_test)))
    test_results.append(run_test("get_user_network (current user)", lambda: get_user_network_func(current_user_id_for_test)))
    test_results.append(run_test("search_users", lambda: search_users_func("test")))
    test_results.append(run_test("get_user_sections (specific user)", lambda: get_user_sections_func(current_user_id_for_test)))
    test_results.append(run_test("get_section_info (from user)", lambda: get_section_info_func(section_id_for_test)))
    test_results.append(run_test("get_section_enrollments (from user)", lambda: get_section_enrollments_func(section_id_for_test)))
    test_results.append(run_test("search_courses", lambda: search_courses_func("math")))
    test_results.append(run_test("get_section_assignments (from user)", lambda: get_section_assignments_func(section_id_for_test)))
    test_results.append(run_test("get_assignment_details (from section)", lambda: get_assignment_details_func(section_id_for_test, assignment_id_for_test)))
    test_results.append(run_test("get_assignment_submissions (from section)", lambda: get_assignment_submissions_func(section_id_for_test, assignment_id_for_test)))
    test_results.append(run_test("get_user_grades (current user)", lambda: get_user_grades_func(current_user_id_for_test)))
    test_results.append(run_test("get_user_grades_by_section (from user)", lambda: get_user_grades_by_section_func(current_user_id_for_test, section_id_for_test)))
    test_results.append(run_test("get_section_pages (from user)", lambda: get_section_pages_func(section_id_for_test)))
    test_results.append(run_test("get_page_details (dummy)", lambda: get_page_details_func("123456", section_id_for_test)))
    test_results.append(run_test("get_messages", get_messages_func))
    test_results.append(run_test("get_message_thread (dummy)", lambda: get_message_thread_func("123456")))
    test_results.append(run_test("get_section_discussions (from user)", lambda: get_section_discussions_func(section_id_for_test)))
    test_results.append(run_test("get_section_blog_posts (from user)", lambda: get_section_blog_posts_func(section_id_for_test)))
    test_results.append(run_test("get_section_events (from user)", lambda: get_section_events_func(section_id_for_test)))
    test_results.append(run_test("get_section_grading_scale (from user)", lambda: get_section_grading_scale_func(section_id_for_test)))
    test_results.append(run_test("get_section_rubrics (from user)", lambda: get_section_rubrics_func(section_id_for_test)))
    test_results.append(run_test("get_user_feed", get_user_feed_func))
    
    return test_results

def print_test_results(results: List[Dict[str, Any]]):
    """Print formatted test results."""
    print("\n" + "="*80)
    print("TEST RESULTS SUMMARY")
    print("="*80)
    
    total_tests = len(results)
    passed_tests = len([r for r in results if r['status'] == 'PASS'])
    failed_tests = len([r for r in results if r['status'] == 'FAIL'])
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {failed_tests}")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.2f}%")
    
    print("\n" + "-"*80)
    print("DETAILED RESULTS")
    print("-"*80)
    
    for i, result in enumerate(results, 1):
        status_symbol = "✓" if result['status'] == 'PASS' else "✗"
        print(f"{i:2d}. {status_symbol} {result['test_name']:<40} [{result['status']:<4}] ({result['duration']:.3f}s)")
        
        if result['status'] == 'FAIL':
            print(f"    Error: {result['error']}")
    
    print("\n" + "-"*80)
    print("FAILED TEST DETAILS")
    print("-"*80)
    
    failed_results = [r for r in results if r['status'] == 'FAIL']
    if not failed_results:
        print("All tests passed!")
    else:
        for result in failed_results:
            print(f"\nTest: {result['test_name']}")
            print(f"Error: {result['error']}")
            print("Full traceback:")
            print(result['traceback'])

def main():
    """Main function to run all tests and display results."""
    print("Running tests for all getter tools in app.py and schoolopy_helper.py...")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    results = run_all_tests()
    print_test_results(results)
    
    return results

if __name__ == "__main__":
    main()
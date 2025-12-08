import os
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app import agent
from tool.schoolopy_helper import get_schoolopy_tools
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from tool.schoolopy_helper import get_schoolopy_tools, get_current_user_info, get_user_sections, get_section_assignments

load_dotenv()

def get_assignments_due_next_2_weeks():
    """Get assignments due in the next 2 weeks for current user"""
    
    # Initialize tools
    tools = get_schoolopy_tools()
    
    # Get current user info
    user_info = get_current_user_info.invoke({})
    if "error" in user_info:
        print(f"Error getting user info: {user_info}")
        return
    
    print(f"Current user: {user_info.get('name_display', 'Unknown')}")
    print(f"User ID: {user_info.get('id', 'Unknown')}")
    
    # Get user's sections/courses
    sections = get_user_sections.invoke({})
    if isinstance(sections, list) and len(sections) > 0 and "error" in sections[0]:
        print(f"Error getting sections: {sections[0]}")
        return
    
    print(f"\nFound {len(sections)} sections:")
    
    # Calculate date range (next 2 weeks)
    now = datetime.now()
    two_weeks_later = now + timedelta(days=14)
    
    print(f"\nLooking for assignments due between {now.strftime('%Y-%m-%d')} and {two_weeks_later.strftime('%Y-%m-%d')}")
    
    all_assignments = []
    
    for section in sections:
        section_id = section.get('id')
        section_name = section.get('course_title', 'Unknown Course')
        
        print(f"\n--- Checking section: {section_name} (ID: {section_id}) ---")
        
        # Get assignments for this section
        assignments = get_section_assignments.invoke({"section_id": section_id})
        if isinstance(assignments, list) and len(assignments) > 0 and "error" in assignments[0]:
            print(f"Error getting assignments: {assignments[0]}")
            continue
        
        print(f"Found {len(assignments)} assignments")
        
        for assignment in assignments:
            due_date_str = assignment.get('due')
            if not due_date_str:
                continue
            
            # Parse due date (Schoology typically returns ISO format)
            try:
                due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
                # Convert to local timezone if needed, for now assume UTC
                due_date = due_date.replace(tzinfo=None)
                
                # Check if assignment is due in the next 2 weeks
                if now <= due_date <= two_weeks_later:
                    assignment_info = {
                        'section': section_name,
                        'assignment_title': assignment.get('title', 'No Title'),
                        'due_date': due_date_str,
                        'description': assignment.get('description', 'No Description'),
                        'max_points': assignment.get('max_points', 'N/A'),
                        'assignment_id': assignment.get('id', 'N/A')
                    }
                    all_assignments.append(assignment_info)
                    print(f"  ✓ {assignment_info['assignment_title']} - Due: {due_date_str}")
                    
            except Exception as e:
                print(f"  ⚠ Could not parse due date '{due_date_str}' for assignment '{assignment.get('title')}'")
    
    # Display results
    print(f"\n{'='*50}")
    print(f"SUMMARY: Found {len(all_assignments)} assignments due in the next 2 weeks")
    print(f"{'='*50}")
    
    if all_assignments:
        # Sort by due date
        all_assignments.sort(key=lambda x: x['due_date'])
        
        for assignment in all_assignments:
            print(f"\n📚 {assignment['section']}")
            print(f"   📝 {assignment['assignment_title']}")
            print(f"   📅 Due: {assignment['due_date']}")
            print(f"   💯 Max Points: {assignment['max_points']}")
            print(f"   📄 ID: {assignment['assignment_id']}")
            if assignment['description'] and assignment['description'] != 'No Description':
                # Truncate long descriptions
                desc = assignment['description'][:100] + "..." if len(assignment['description']) > 100 else assignment['description']
                print(f"   📖 Description: {desc}")
    else:
        print("No assignments found due in the next 2 weeks.")

if __name__ == "__main__":
    get_assignments_due_next_2_weeks()

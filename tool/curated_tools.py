import schoolopy
import os
from dotenv import load_dotenv
from langchain.tools import tool
from typing import Optional, List, Dict, Any, Union
from datetime import datetime, timedelta

# Import models if needed for Event creation (as referenced in original file)

load_dotenv()

sc = schoolopy.Schoology(schoolopy.Auth(os.getenv("SCHOOLOGY_KEY"), os.getenv("SCHOOLOGY_SECRET")))

# ======================
# CURATED USER & PROFILE TOOLS
# ======================

@tool
def get_current_user_courses() -> List[Dict[str, Any]]:
    """Get all courses/sections for the currently authenticated user."""
    try:
        # Get user's sections/courses
        sections = sc.get_sections()
        return [section.__dict__ for section in sections]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_current_user_assignments() -> List[Dict[str, Any]]:
    """Get all assignments for the currently authenticated user across all their courses."""
    try:
        # Get current user's sections
        sections = sc.get_sections()
        all_assignments = []
        
        for section in sections:
            section_assignments = sc.get_assignments(section.id, with_attachments=False)
            for assignment in section_assignments:
                assignment_dict = assignment.__dict__
                assignment_dict['section_title'] = section.course_title
                assignment_dict['section_id'] = section.id
                all_assignments.append(assignment_dict)
        
        return all_assignments
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_current_user_assignments_due_next_2_weeks() -> List[Dict[str, Any]]:
    """Get assignments due in the next 2 weeks for the currently authenticated user."""
    try:
        # Get current user's sections
        sections = sc.get_sections()
        all_assignments = []
        
        # Calculate date range (next 2 weeks)
        now = datetime.now()
        two_weeks_later = now + timedelta(days=14)
        
        for section in sections:
            section_assignments = sc.get_assignments(section.id)
            for assignment in section_assignments:
                due_date_str = assignment.due
                if not due_date_str:
                    continue
                
                # Parse due date (Schoology typically returns ISO format)
                try:
                    due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
                    # Convert to local timezone if needed, for now assume UTC
                    due_date = due_date.replace(tzinfo=None)
                    
                    # Check if assignment is due in the next 2 weeks
                    if now <= due_date <= two_weeks_later:
                        assignment_dict = assignment.__dict__
                        assignment_dict['section_title'] = section.course_title
                        assignment_dict['section_id'] = section.id
                        all_assignments.append(assignment_dict)
                        
                except Exception as e:
                    continue  # Skip assignments with invalid due dates
        
        return all_assignments
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_current_user_assignments_overdue() -> List[Dict[str, Any]]:
    """Get overdue assignments for the currently authenticated user."""
    try:
        # Get current user's sections
        sections = sc.get_sections()
        all_assignments = []
        
        # Calculate date range (overdue = due before now)
        now = datetime.now()
        
        for section in sections:
            section_assignments = sc.get_assignments(section.id)
            for assignment in section_assignments:
                due_date_str = assignment.due
                if not due_date_str:
                    continue
                
                # Parse due date (Schoology typically returns ISO format)
                try:
                    due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
                    # Convert to local timezone if needed, for now assume UTC
                    due_date = due_date.replace(tzinfo=None)
                    
                    # Check if assignment is overdue
                    if due_date < now:
                        assignment_dict = assignment.__dict__
                        assignment_dict['section_title'] = section.course_title
                        assignment_dict['section_id'] = section.id
                        all_assignments.append(assignment_dict)
                        
                except Exception as e:
                    continue  # Skip assignments with invalid due dates
        
        return all_assignments
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_current_user_grades() -> List[Dict[str, Any]]:
    """Get all grades for the currently authenticated user across all sections."""
    try:
        # Get current user info to ensure we're authenticated
        user_info = sc.get_me()
        user_id = user_info.id
        
        # Get user's grades
        grades = sc.get_user_grades(user_id)
        return [grade.__dict__ for grade in grades]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_current_user_info() -> Dict[str, Any]:
    """Get information about the currently authenticated user in Schoology."""
    try:
        return sc.get_me().__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

# ======================
# CURATED COURSE & SECTION TOOLS
# ======================

@tool
def get_user_courses() -> List[Dict[str, Any]]:
    """Get all course sections for the current user (simplified version)."""
    try:
        sections = sc.get_sections()
        return [section.__dict__ for section in sections]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def search_courses_by_name(course_name: str) -> List[Dict[str, Any]]:
    """Search for courses by name.
    
    Args:
        course_name: Name of the course to search for
    """
    try:
        return sc.search_courses(course_name.split())
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# ==========================
# CURATED ASSIGNMENT & GRADE TOOLS
# ==========================

@tool
def get_assignments_by_course(course_id: str) -> List[Dict[str, Any]]:
    """Get all assignments for a specific course/section.
    
    Args:
        course_id: The Schoology section ID
    """
    try:
        return [assignment.__dict__ for assignment in sc.get_assignments(course_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_assignment_details_by_title(course_id: str, title: str) -> List[Dict[str, Any]]:
    """Get assignment details for assignments with a specific title in a course.
    
    Args:
        course_id: The Schoology section ID
        title: The title of the assignment to search for
    """
    try:
        all_assignments = sc.get_assignments(course_id)
        matching_assignments = [a.__dict__ for a in all_assignments if title.lower() in a.title.lower()]
        return matching_assignments
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# =====================
# CURATED CONTENT TOOLS
# =====================

@tool
def get_course_pages(course_id: str) -> List[Dict[str, Any]]:
    """Get all pages/content in a specific course section.
    
    Args:
        course_id: The Schoology section ID
    """
    try:
        return [page.__dict__ for page in sc.get_pages(course_id, True, True)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# =====================
# CURATED COMMUNICATION TOOLS
# =====================

@tool
def get_current_user_messages(folder: str = "inbox") -> List[Dict[str, Any]]:
    """Get messages from a specific folder (inbox or sent) for the current user.
    
    Args:
        folder: Message folder to retrieve from - either 'inbox' or 'sent' (default: 'inbox')
    """
    try:
        return [message.__dict__ for message in sc.get_messages(folder)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_current_user_discussions() -> List[Dict[str, Any]]:
    """Get all discussions in all course sections for the current user."""
    try:
        # Get current user's sections
        sections = sc.get_sections()
        all_discussions = []
        
        for section in sections:
            section_discussions = sc.get_discussions(section_id=section.id)
            for discussion in section_discussions:
                discussion_dict = discussion.__dict__
                discussion_dict['section_title'] = section.course_title
                discussion_dict['section_id'] = section.id
                all_discussions.append(discussion_dict)
        
        return all_discussions
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_current_user_blog_posts() -> List[Dict[str, Any]]:
    """Get all blog posts in all course sections for the current user."""
    try:
        # Get current user's sections
        sections = sc.get_sections()
        all_blog_posts = []
        
        for section in sections:
            section_blog_posts = sc.get_blog_posts(section_id=section.id)
            for post in section_blog_posts:
                post_dict = post.__dict__
                post_dict['section_title'] = section.course_title
                post_dict['section_id'] = section.id
                all_blog_posts.append(post_dict)
        
        return all_blog_posts
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# =====================
# CURATED EVENT & CALENDAR TOOLS
# =====================

@tool
def get_current_user_events() -> List[Dict[str, Any]]:
    """Get all events in all course sections for the current user."""
    try:
        # Get current user's sections
        sections = sc.get_sections()
        all_events = []
        
        for section in sections:
            section_events = sc.get_events(section_id=section.id)
            for event in section_events:
                event_dict = event.__dict__
                event_dict['section_title'] = section.course_title
                event_dict['section_id'] = section.id
                all_events.append(event_dict)
        
        return all_events
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_current_user_events_next_week() -> List[Dict[str, Any]]:
    """Get events in the next week in all course sections for the current user."""
    try:
        # Get current user's sections
        sections = sc.get_sections()
        all_events = []
        
        # Calculate date range (next week)
        now = datetime.now()
        one_week_later = now + timedelta(days=7)
        
        for section in sections:
            section_events = sc.get_events(section_id=section.id)
            for event in section_events:
                start_date_str = event.start_date
                if not start_date_str:
                    continue
                
                # Parse start date
                try:
                    start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
                    # Convert to local timezone if needed, for now assume UTC
                    start_date = start_date.replace(tzinfo=None)
                    
                    # Check if event is in the next week
                    if now <= start_date <= one_week_later:
                        event_dict = event.__dict__
                        event_dict['section_title'] = section.course_title
                        event_dict['section_id'] = section.id
                        all_events.append(event_dict)
                        
                except Exception as e:
                    continue  # Skip events with invalid dates
        
        return all_events
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# =====================
# CURATED UPDATE FEED TOOLS
# =====================

@tool
def get_current_user_feed() -> List[Dict[str, Any]]:
    """Get the update feed for the current user (similar to home feed)."""
    try:
        return [update.__dict__ for update in sc.get_feed()]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]


def get_curated_tools():
    """Return a list of all curated tools."""
    return [
        get_current_user_courses,
        get_current_user_assignments,
        get_current_user_assignments_due_next_2_weeks,
        get_current_user_assignments_overdue,
        get_current_user_grades,
        get_current_user_info,
        get_user_courses,
        search_courses_by_name,
        get_assignments_by_course,
        get_assignment_details_by_title,
        get_course_pages,
        get_current_user_messages,
        get_current_user_discussions,
        get_current_user_blog_posts,
        get_current_user_events,
        get_current_user_events_next_week,
        get_current_user_feed,
    ]
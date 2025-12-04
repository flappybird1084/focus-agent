import schoolopy
import os
from dotenv import load_dotenv
from langchain.tools import tool
load_dotenv()

sc = schoolopy.Schoology(schoolopy.Auth(os.getenv("SCHOOLOGY_KEY"), os.getenv("SCHOOLOGY_SECRET")))

from typing import Optional, List, Dict, Any, Union

# ======================
# USER & PROFILE TOOLS
# ======================

@tool
def get_current_user_info() -> Dict[str, Any]:
    """Get information about the currently authenticated user in Schoology."""
    try:
        return sc.get_me().__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

@tool
def get_user_info(user_id: str) -> Dict[str, Any]:
    """Get detailed information about a specific user by their ID.
    
    Args:
        user_id: The Schoology user ID
    """
    try:
        return sc.get_user(user_id).__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

@tool
def get_user_network(user_id: str) -> List[Dict[str, Any]]:
    """Get the network connections (friends) of a specific user.
    
    Args:
        user_id: The Schoology user ID
    """
    try:
        return [user.__dict__ for user in sc.get_user_network(user_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def search_users(keywords: str) -> List[Dict[str, Any]]:
    """Search for users by keywords (name, email, etc.).
    
    Args:
        keywords: Space-separated search terms
    """
    try:
        return sc.search_users(keywords.split())
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# ======================
# COURSE & SECTION TOOLS
# ======================

@tool
def get_user_sections(user_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get all course sections for a user. If no user ID is provided, gets sections for the current user.
    
    Args:
        user_id: Optional Schoology user ID (defaults to current user)
    """
    try:
        if user_id:
            return [section.__dict__ for section in sc.get_user_sections(user_id)]
        return [section.__dict__ for section in sc.get_sections()]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_section_info(section_id: str) -> Dict[str, Any]:
    """Get detailed information about a specific course section.
    
    Args:
        section_id: The Schoology section ID
    """
    try:
        return sc.get_section(section_id).__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

@tool
def get_section_enrollments(section_id: str) -> List[Dict[str, Any]]:
    """Get all student enrollments in a specific section.
    
    Args:
        section_id: The Schoology section ID
    """
    try:
        return [enrollment.__dict__ for enrollment in sc.get_section_enrollments(section_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def search_courses(keywords: str) -> List[Dict[str, Any]]:
    """Search for courses by keywords.
    
    Args:
        keywords: Space-separated search terms
    """
    try:
        return sc.search_courses(keywords.split())
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# ==========================
# ASSIGNMENT & GRADE TOOLS
# ==========================

@tool
def get_section_assignments(section_id: str, with_attachments: bool = True) -> List[Dict[str, Any]]:
    """Get all assignments for a specific course section.
    
    Args:
        section_id: The Schoology section ID
        with_attachments: Whether to include attachment information (default: True)
    """
    # return [assignment.__dict__ for assignment in sc.get_assignments(section_id, with_attachments)]
    try:
        return [assignment.__dict__ for assignment in sc.get_assignments(section_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_assignment_details(section_id: str, assignment_id: str, with_attachments: bool = True) -> Dict[str, Any]:
    """Get detailed information about a specific assignment.
    
    Args:
        section_id: The Schoology section ID
        assignment_id: The assignment ID
        with_attachments: Whether to include attachment information (default: True)
    """
    # return sc.get_assignment(section_id, assignment_id, with_attachments).__dict__
    try:
        return sc.get_assignment(section_id, assignment_id).__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

@tool
def get_assignment_submissions(section_id: str, assignment_id: str, with_attachments: bool = True) -> List[Dict[str, Any]]:
    """Get all submissions for a specific assignment.
    
    Args:
        section_id: The Schoology section ID
        assignment_id: The assignment ID
        with_attachments: Whether to include attachment information (default: True)
    """
    try:
        return [submission.__dict__ for submission in sc.get_assignment_submissions(section_id, assignment_id, with_attachments)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_user_grades(user_id: str) -> List[Dict[str, Any]]:
    """Get all grades for a specific student across all sections.
    
    Args:
        user_id: The Schoology user ID
    """
    try:
        return [grade.__dict__ for grade in sc.get_user_grades(user_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_user_grades_by_section(user_id: str, section_id: str) -> List[Dict[str, Any]]:
    """Get grades for a specific student in a specific section.
    
    Args:
        user_id: The Schoology user ID
        section_id: The Schoology section ID
    """
    try:
        return [grade.__dict__ for grade in sc.get_user_grades_by_section(user_id, section_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# =====================
# CONTENT TOOLS
# =====================

@tool
def get_section_pages(section_id: str, with_content: bool = True, with_attachments: bool = True) -> List[Dict[str, Any]]:
    """Get all pages/content in a specific course section.
    
    Args:
        section_id: The Schoology section ID
        with_content: Whether to include page content (default: True)
        with_attachments: Whether to include attachment information (default: True)
    """
    try:
        return [page.__dict__ for page in sc.get_pages(section_id, with_content, with_attachments)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_page_details(page_id: str, section_id: str, with_attachments: bool = True) -> Dict[str, Any]:
    """Get detailed information about a specific page.
    
    Args:
        page_id: The page ID
        section_id: The Schoology section ID
        with_attachments: Whether to include attachment information (default: True)
    """
    try:
        return sc.get_section_page(page_id, section_id, with_attachments).__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

# =====================
# COMMUNICATION TOOLS
# =====================

@tool
def get_messages(folder: str = "inbox") -> List[Dict[str, Any]]:
    """Get messages from a specific folder (inbox or sent).
    
    Args:
        folder: Message folder to retrieve from - either 'inbox' or 'sent' (default: 'inbox')
    """
    try:
        return [message.__dict__ for message in sc.get_messages(folder)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_message_thread(message_id: str) -> List[Dict[str, Any]]:
    """Get all messages in a specific message thread.
    
    Args:
        message_id: The message thread ID
    """
    try:
        return [message.__dict__ for message in sc.get_message(message_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def send_message(subject: str, content: str, recipient_ids: List[str]) -> Dict[str, Any]:
    """Send a new message to one or more recipients.
    
    Args:
        subject: Message subject line
        content: Message body content
        recipient_ids: List of Schoology user IDs to send the message to
    """
    try:
        return sc.send_message(subject, content, recipient_ids).__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

@tool
def get_section_discussions(section_id: str) -> List[Dict[str, Any]]:
    """Get all discussions in a specific course section.
    
    Args:
        section_id: The Schoology section ID
    """
    try:
        return [discussion.__dict__ for discussion in sc.get_discussions(section_id=section_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def get_section_blog_posts(section_id: str) -> List[Dict[str, Any]]:
    """Get all blog posts in a specific course section.
    
    Args:
        section_id: The Schoology section ID
    """
    try:
        return [post.__dict__ for post in sc.get_blog_posts(section_id=section_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# =====================
# EVENT & CALENDAR TOOLS
# =====================

@tool
def get_section_events(section_id: str) -> List[Dict[str, Any]]:
    """Get all events in a specific course section.
    
    Args:
        section_id: The Schoology section ID
    """
    try:
        return [event.__dict__ for event in sc.get_events(section_id=section_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

@tool
def create_section_event(event_data: Dict[str, Any], section_id: str) -> Dict[str, Any]:
    """Create a new event in a specific course section.
    
    Args:
        event_data: Dictionary containing event details (title, description, start/end times, etc.)
        section_id: The Schoology section ID
    """
    from .models import Event
    try:
        from .models import Event
        event = Event(event_data)
        return sc.create_event(event, section_id=section_id).__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

# =====================
# GRADING TOOLS
# =====================

@tool
def get_section_grading_scale(section_id: str) -> Dict[str, Any]:
    """Get the grading scale used in a specific course section.
    
    Args:
        section_id: The Schoology section ID
    """
    try:
        return sc.get_grading_scale(section_id).__dict__
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}

@tool
def get_section_rubrics(section_id: str) -> List[Dict[str, Any]]:
    """Get all rubrics used in a specific course section.
    
    Args:
        section_id: The Schoology section ID
    """
    try:
        return [rubric.__dict__ for rubric in sc.get_rubrics(section_id)]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]

# =====================
# UPDATE FEED TOOLS
# =====================

@tool
def get_user_feed() -> List[Dict[str, Any]]:
    """Get the update feed for the current user (similar to home feed)."""
    try:
        return [update.__dict__ for update in sc.get_feed()]
    except Exception as e:
        return [{"error": f"This tool call failed with error {e}"}]


def get_schoolopy_tools():
    """Return a list of all Schoology tools."""
    return [
        get_current_user_info,
        get_user_info,
        get_user_network,
        search_users,
        get_user_sections,
        get_section_info,
        get_section_enrollments,
        search_courses,
        get_section_assignments,
        get_assignment_details,
        get_assignment_submissions,
        get_user_grades,
        get_user_grades_by_section,
        get_section_pages,
        get_page_details,
        get_messages,
        get_message_thread,
        send_message,
        get_section_discussions,
        get_section_blog_posts,
        get_section_events,
        create_section_event,
        get_section_grading_scale,
        get_section_rubrics,
        get_user_feed,
    ]
import os
from datetime import datetime
from langchain.tools import tool
from typing import Dict, Any


@tool
def get_current_date() -> Dict[str, Any]:
    """Get the current date in various formats.
    
    Returns:
        Dictionary containing the current date in different formats
    """
    try:
        # Use local timezone-aware datetime so both date and local time are accurate
        now = datetime.now().astimezone()
        return {
            "current_date_iso": now.strftime("%Y-%m-%d"),
            "current_datetime_iso": now.isoformat(),
            "current_date_readable": now.strftime("%A, %B %d, %Y"),
            "current_time_24h": now.strftime("%H:%M:%S"),
            "current_time_12h": now.strftime("%I:%M:%S %p"),
            "current_time_local": now.strftime("%H:%M:%S %Z"),
            "timestamp": now.timestamp()
        }
    except Exception as e:
        return {"error": f"This tool call failed with error {e}"}


@tool
def edit_todo_list(content: str) -> str:
    """Edit the todo list file with the provided content."""
    try:
        # Ensure the data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Write the content to the todo list file
        with open("data/todolist.txt", "w") as f:
            f.write(content)
        
        return "Todo list updated successfully"
    except Exception as e:
        return f"Error updating todo list: {str(e)}"


@tool
def view_todo_list() -> str:
    """View the current todo list."""
    try:
        # Ensure the data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Read the content from the todo list file
        with open("data/todolist.txt", "r") as f:
            content = f.read()
            
            return content
    except Exception as e:
        return f"Error viewing todo list: {str(e)}"
        


def get_tool_helper_tools():
    """Return a list of all tool helper tools."""
    return [
        get_current_date,
        edit_todo_list,
        view_todo_list,
    ]

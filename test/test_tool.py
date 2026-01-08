from tool.curated_tools import get_current_user_assignments

resp = get_current_user_assignments.invoke({})
print(resp)

from typing import List, Dict, Optional, Any

def summarize_tools(tools: List[Any]) -> str:
    """Generate a string summary of tools for LLM prompt injection."""
    return "\n".join(
        f"- {tool.name}: {getattr(tool, 'description', 'No description provided.')}"
        for tool in tools
    )

def filter_tools_by_hint(tools: List[Any], hint: Optional[str] = None) -> List[Any]:
    """Filter tools by hint if provided."""
    if not hint:
        return tools
    hint_lower = hint.lower()
    filtered = [tool for tool in tools if hint_lower in tool.name.lower()]
    return filtered if filtered else tools

def get_tool_map(tools: List[Any]) -> Dict[str, Any]:
    """Return a dict of tool_name → tool object for fast lookup."""
    return {tool.name: tool for tool in tools}

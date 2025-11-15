# modules/__init__.py
"""
Modules for agent components
Perception, Decision, Action, Memory, Tools, and Model Management
"""
from .perception import extract_perception, PerceptionResult
from .decision import generate_plan
from .action import parse_function_call, ToolCallResult
from .model_manager import ModelManager
from .tools import summarize_tools, filter_tools_by_hint, get_tool_map

# Memory is optional for this assignment
try:
    from .memory import MemoryManager, MemoryItem
    __all__ = [
        'extract_perception', 'PerceptionResult',
        'generate_plan',
        'parse_function_call', 'ToolCallResult',
        'ModelManager',
        'summarize_tools', 'filter_tools_by_hint', 'get_tool_map',
        'MemoryManager', 'MemoryItem'
    ]
except ImportError:
    __all__ = [
        'extract_perception', 'PerceptionResult',
        'generate_plan',
        'parse_function_call', 'ToolCallResult',
        'ModelManager',
        'summarize_tools', 'filter_tools_by_hint', 'get_tool_map'
    ]

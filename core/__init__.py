# core/__init__.py
"""
Core module for agent architecture
Contains session management and agent loop
"""
from .session import MultiMCP
from .loop import AgentLoop

__all__ = ['MultiMCP', 'AgentLoop']

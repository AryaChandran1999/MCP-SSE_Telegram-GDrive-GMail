from typing import Dict, Any, Union
from pydantic import BaseModel
import ast
import datetime

def log(stage: str, msg: str):
    now = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] [{stage}] {msg}")

class ToolCallResult(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    result: Union[str, list, dict]
    raw_response: Any

def parse_function_call(response: str) -> tuple[str, Dict[str, Any]]:
    """Parses a FUNCTION_CALL string, always returning tool name as a string."""
    try:
        if not response.startswith("FUNCTION_CALL:"):
            raise ValueError("Invalid function call format.")
        
        _, raw = response.split(":", 1)
        parts = [p.strip() for p in raw.split("|")]
        tool_name = parts[0]  # <-- TOOL NAME AS STRING (not a list!)
        param_parts = parts[1:]
        
        args = {}
        for part in param_parts:
            if "=" not in part:
                raise ValueError(f"Invalid parameter: {part}")
            
            key, val = part.split("=", 1)
            # Try parsing as literal (int, float, etc) if possible
            try:
                parsed_val = ast.literal_eval(val)
            except Exception:
                parsed_val = val.strip()
            
            keys = key.split(".")
            current = args
            for k in keys[:-1]:
                current = current.setdefault(k, {})
            current[keys[-1]] = parsed_val
        
        log("parser", f"Parsed: {tool_name} → {args}")
        return tool_name, args
        
    except Exception as e:
        log("parser", f"❌ Parse failed: {e}")
        raise


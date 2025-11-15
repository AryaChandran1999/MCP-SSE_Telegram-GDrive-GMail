# modules/perception.py
from typing import List, Optional
from pydantic import BaseModel
import os
import re
import json
from dotenv import load_dotenv
from modules.model_manager import ModelManager


model = ModelManager()


class PerceptionResult(BaseModel):
    user_input: str
    intent: Optional[str] = None
    entities: List[str] = []
    tool_hint: Optional[str] = None


async def extract_perception(user_input: str) -> PerceptionResult:
    """Uses LLMs to extract structured info."""
    prompt = f"""
You are an AI that extracts structured facts from user input.

Input: "{user_input}"

Return the response as a Python dictionary with keys:
- intent: (brief phrase about what the user wants)
- entities: a list of strings representing keywords or values
- tool_hint: (name of the MCP tool that might be useful, if any)
- user_input: same as above

Output only the dictionary on a single line. Do NOT wrap it in ```
"""
    
    try:
        response = await model.generate_text(prompt)
        raw = response.strip()
        
        if not raw or raw.lower() in ["none", "null", "undefined"]:
            raise ValueError("Empty or null model output")
        
        # Clean markdown formatting (FIXED LINE)
                # Clean markdown formatting (CORRECT FIX)
        clean = re.sub(r"^``````$", "", raw, flags=re.MULTILINE).strip()

        
        try:
            parsed = json.loads(clean)
        except Exception as json_error:
            print(f"[perception] JSON parsing failed: {json_error}")
            parsed = {}
        
        # Ensure keys
        if not isinstance(parsed, dict):
            raise ValueError("Parsed LLM output is not a dict")
        
        if "user_input" not in parsed:
            parsed["user_input"] = user_input
        if "intent" not in parsed:
            parsed["intent"] = None
        
        # Fix entities if it's a dict
        if isinstance(parsed.get("entities"), dict):
            parsed["entities"] = list(parsed["entities"].values())
        
        parsed["user_input"] = user_input
        return PerceptionResult(**parsed)
        
    except Exception as e:
        print(f"[perception] ⚠️ LLM perception failed: {e}")
        return PerceptionResult(user_input=user_input)

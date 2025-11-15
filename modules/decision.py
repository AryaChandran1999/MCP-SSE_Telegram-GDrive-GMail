from typing import List, Optional
from modules.perception import PerceptionResult
from modules.model_manager import ModelManager
from dotenv import load_dotenv
import datetime

load_dotenv()

model = ModelManager()

def log(stage: str, msg: str):
    now = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] [{stage}] {msg}")

async def generate_plan(
    perception: PerceptionResult,
    memory_items: List,
    tool_descriptions: Optional[str] = None,
    step_num: int = 1,
    max_steps: int = 7
) -> str:
    """Generates the next step plan for the agent."""
    memory_texts = "\n".join(f"- {m}" for m in memory_items) if memory_items else "None"
    tool_context = f"\nYou have access to the following tools:\n{tool_descriptions}" if tool_descriptions else ""

    prompt = f"""
You are a reasoning-driven AI agent with access to tools. 
You are expected to answer the user query by:
1. Producing the answer as text.
2. Creating a Google Sheet with the answer.
3. Sharing the link to that sheet with the user by email.

For every query, you are required to follow this flow: (a) gather data, (b) create a Google Sheet, (c) send the sheet link via email, (d) confirm completion.
You must never skip any step.

Respond in **exactly one line** using:
- FUNCTION_CALL: tool_name|param1=value1|param2=value2
- FINAL_ANSWER: [your final result or confirmation]

🧠 Context:
- Step: {step_num} of {max_steps}
- Memory: {memory_texts}
{tool_context}

🎯 Input Summary:
- User input: "{perception.user_input}"
- Intent: {perception.intent}
- Entities: {', '.join(perception.entities)}

Examples (with real tool signatures):
- FUNCTION_CALL: search|query=Current F1 driver standings
- FUNCTION_CALL: create_sheet|title=F1 Standings|contents=Lando Norris - 390 points\nMax Verstappen - 341 points...
- FUNCTION_CALL: send_sheet_link_email|to=the_users_email@gmail.com|sheet_url=https://docs.google.com/spreadsheets/d/...|query=Current F1 driver standings
- FINAL_ANSWER: [Google Sheet with F1 standings has been emailed to you]

Rules:
- Do NOT invent tools. Use only the tools listed above.
- For factual queries, always start with the search tool to gather data.
- Always use the actual tool names and argument formats as above and as listed in the tool context.
- NEVER SKIP creating the sheet or emailing the result.
- If you have already created the required sheet for the user, DO NOT create additional or duplicate sheets.
- Only use FUNCTION_CALL or FINAL_ANSWER, never explanation text.
- Final attempt must end with FINAL_ANSWER.

"""
    
    try:
        raw = (await model.generate_text(prompt)).strip()
        log("plan", f"LLM output: {raw}")
        
        for line in raw.splitlines():
            if line.strip().startswith("FUNCTION_CALL:") or line.strip().startswith("FINAL_ANSWER:"):
                return line.strip()
        
        return "FINAL_ANSWER: [unknown]"
        
    except Exception as e:
        log("plan", f"⚠️ Planning failed: {e}")
        return "FINAL_ANSWER: [unknown]"

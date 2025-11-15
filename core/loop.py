# core/loop.py
"""Agent Loop - Perception → Decision → Action cycle"""
import asyncio
from typing import Optional
from modules.perception import extract_perception
from modules.decision import generate_plan
from modules.action import parse_function_call
from modules.tools import summarize_tools
import datetime

def log(stage: str, msg: str):
    now = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] [{stage}] {msg}")

class AgentLoop:
    def __init__(self, user_input: str, dispatcher):
        self.user_input = user_input
        self.dispatcher = dispatcher
        self.memory = []
        self.max_steps = 7
    
    async def run(self) -> str:
        """Main agent loop"""
        log("agent", f"Starting agent with input: '{self.user_input}'")
        
        # Perception phase
        perception = await extract_perception(self.user_input)
        log("perception", f"Intent: {perception.intent}")
        log("perception", f"Entities: {perception.entities}")
        
        # Get tool descriptions
        tools = self.dispatcher.get_all_tools()
        tool_descriptions = summarize_tools(tools)
        
        # Iterative decision-action loop
        for step in range(1, self.max_steps + 1):
            log("loop", f"=== Step {step}/{self.max_steps} ===")
            
            # Decision phase
            plan = await generate_plan(
                perception=perception,
                memory_items=self.memory,
                tool_descriptions=tool_descriptions,
                step_num=step,
                max_steps=self.max_steps
            )
            
            log("decision", f"Plan: {plan}")
            
            # Check if final answer
            if plan.startswith("FINAL_ANSWER:"):
                final = plan.replace("FINAL_ANSWER:", "").strip()
                log("agent", f"✅ Final answer reached: {final}")
                return plan
            
            # Action phase - parse and execute function call
            if plan.startswith("FUNCTION_CALL:"):
                try:
                    tool_name, arguments = parse_function_call(plan)
                    log("action", f"Executing: {tool_name} with {arguments}")
                    
                    result = await self.dispatcher.call_tool(tool_name, arguments)
                    
                    # Extract text from MCP result
                    if hasattr(result, 'content'):
                        # MCP sometimes returns a list of dicts (not objects)
                        if isinstance(result.content, list):
                            result_text = str([
                                c["text"] if isinstance(c, dict) and "text" in c
                                else (getattr(c, "text", str(c)))
                                for c in result.content
                            ])
                        else:
                            result_text = str(result.content)
                    else:
                        # If result itself is a list, unwrap to safe string
                        if isinstance(result, list):
                            result_text = str([
                                x["text"] if isinstance(x, dict) and "text" in x
                                else (getattr(x, "text", str(x)))
                                for x in result
                            ])
                        else:
                            result_text = str(result)


                    
                    log("action", f"Result: {result_text[:200]}...")
                    
                    # Store in memory
                    self.memory.append(f"Tool: {tool_name}, Result: {result_text}")
                    
                except Exception as e:
                    log("action", f"❌ Tool execution failed: {e}")
                    self.memory.append(f"Tool: {tool_name}, Error: {str(e)}")
        
        # Max steps reached
        log("agent", "⚠️ Max steps reached without final answer")
        return "FINAL_ANSWER: [Task completed, but no explicit final answer generated]"

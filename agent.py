# agent.py
"""Main Agent - Listens to Telegram and processes queries"""
import asyncio
import yaml
import os
from dotenv import load_dotenv
from core.loop import AgentLoop
from core.session import MultiMCP
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def log(stage: str, msg: str):
    import datetime
    now = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] [{stage}] {msg}")

async def process_telegram_query(multi_mcp: MultiMCP, query: str, chat_id: int):
    """Process a query from Telegram"""
    logger.info(f"🤔 Processing: '{query}'")
    
    agent = AgentLoop(user_input=query, dispatcher=multi_mcp)
    
    try:
        final_response = await agent.run()
        return final_response.replace("FINAL_ANSWER:", "").strip()
    except Exception as e:
        logger.error(f"❌ Agent failed: {e}")
        return f"Error: {str(e)}"

async def main():
    print("🧠 Cortex-R Agent Ready (Telegram Mode)")
    
    # Load configs
    with open("config/profiles.yaml", "r") as f:
        profile = yaml.safe_load(f)
    
    mcp_servers = profile.get("mcp_servers", [])
    multi_mcp = MultiMCP(server_configs=mcp_servers)
    
    logger.info("Initializing MCP servers...")
    await multi_mcp.initialize()
    
    logger.info("✅ All servers ready. Listening for Telegram messages...")
    
    last_message = None
    
    # Poll for messages
    while True:
        try:
            result = await multi_mcp.call_tool("get_telegram_message", {})

            # FIX: MCP may return a list of dicts
            if isinstance(result, list) and len(result) > 0:
                result = result[0]
            elif isinstance(result, list):
                result = {}

            if isinstance(result, dict):
                status = result.get("status")
            elif hasattr(result, 'content'):
                import json
                # SAFE: content may be a list of dicts, or an object with .text
                if isinstance(result.content, list) and len(result.content) > 0:
                    # Prefer first dict in list
                    first = result.content[0]
                    if isinstance(first, dict) and "text" in first:
                        content_text = first["text"]
                    else:
                        content_text = getattr(first, "text", str(first))
                elif hasattr(result.content, "text"):
                    content_text = result.content.text
                elif isinstance(result.content, dict) and "text" in result.content:
                    content_text = result.content["text"]
                else:
                    content_text = "{}"
                status = json.loads(content_text).get("status")
                result = json.loads(content_text)

            else:
                status = None

            
            if status == "success":
                query = result.get("text")
                chat_id = result.get("chat_id")
                
                if query and query != last_message:
                    logger.info(f"📨 New message: '{query}'")
                    last_message = query
                    
                    # Process query
                    response = await process_telegram_query(multi_mcp, query, chat_id)
                    
                    # Send response
                    await multi_mcp.call_tool("send_telegram_message", {
                        "message": response,
                        "chat_id": chat_id
                    })
                    
                    logger.info("✅ Response sent")
                    
        except Exception as e:
            logger.error(f"❌ Error in main loop: {e}")
        
        await asyncio.sleep(3)

if __name__ == "__main__":
    asyncio.run(main())

# uv run mcp_servers/telegram_server.py
# uv run mcp_servers/gmail_server.py
# uv run mcp_servers/gdrive_server.py
# uv run mcp_servers/search_server.py
# uv run agent.py


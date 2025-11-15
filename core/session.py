# core/session.py
"""MultiMCP Session Manager - Handles stdio and SSE connections"""
import asyncio
from typing import List, Dict, Any
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.sse import sse_client
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MultiMCP:
    def __init__(self, server_configs: List[Dict]):
        self.server_configs = server_configs
        self.sessions: Dict[str, ClientSession] = {}
        self.exit_stack = AsyncExitStack()
        self.tools: List[Any] = []
        
    async def initialize(self):
        """Initialize all MCP server connections"""
        logger.info(f"🔌 Initializing {len(self.server_configs)} MCP servers...")
        
        for config in self.server_configs:
            try:
                transport = config.get("transport", "stdio")
                
                if transport == "stdio":
                    await self._init_stdio_server(config)
                elif transport == "sse":
                    await self._init_sse_server(config)
                else:
                    logger.warning(f"⚠️ Unknown transport: {transport}")
                    
            except Exception as e:
                logger.error(f"❌ Failed to initialize {config['name']}: {e}")
        
        # Collect all tools
        await self._collect_tools()
        logger.info(f"✅ Initialized {len(self.sessions)} servers with {len(self.tools)} tools")
    
    async def _init_stdio_server(self, config: Dict):
        """Initialize a stdio-based MCP server"""
        name = config["name"]
        logger.info(f"📡 Connecting to stdio server: {name}")
        
        server_params = StdioServerParameters(
            command=config["command"],
            args=config.get("args", []),
            env=config.get("env", None)
        )
        
        streams = await self.exit_stack.enter_async_context(stdio_client(server_params))
        # session = await self.exit_stack.enter_async_context(ClientSession(streams, streams))[3]
        read_stream, write_stream = streams
        session = await self.exit_stack.enter_async_context(ClientSession(read_stream, write_stream))

        
        await session.initialize()
        self.sessions[name] = session
        logger.info(f"✅ Connected to stdio server: {name}")
    
    async def _init_sse_server(self, config: Dict):
        """Initialize an SSE-based MCP server"""
        name = config["name"]
        port = config.get("port", 8080)
        url = f"http://localhost:{port}/sse"
        
        logger.info(f"📡 Connecting to SSE server: {name} at {url}")
        
        # Retry logic for SSE connection
        max_retries = 10
        for attempt in range(max_retries):
            try:
                streams = await self.exit_stack.enter_async_context(sse_client(url))
                # session = await self.exit_stack.enter_async_context(ClientSession(streams, streams))[3]
                # Fix: Properly unpack streams
                read_stream, write_stream = streams
                session = await self.exit_stack.enter_async_context(
                    ClientSession(read_stream, write_stream)
)
                await session.initialize()
                self.sessions[name] = session
                logger.info(f"✅ Connected to SSE server: {name}")
                return
                
            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(f"⚠️ SSE connection attempt {attempt + 1} failed, retrying...")
                    await asyncio.sleep(2)
                else:
                    logger.error(f"❌ Failed to connect to SSE server {name} after {max_retries} attempts: {e}")
                    raise
    
    async def _collect_tools(self):
        """Collect all tools from all connected sessions"""
        self.tools = []
        
        for name, session in self.sessions.items():
            try:
                response = await session.list_tools()
                for tool in response.tools:
                    tool._server_name = name
                    self.tools.append(tool)
                    logger.info(f"  📦 {name}: {tool.name}")
            except Exception as e:
                logger.error(f"❌ Error listing tools from {name}: {e}")
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Call a tool by name across all servers"""
        tool = next((t for t in self.tools if t.name == tool_name), None)
        
        if not tool:
            raise ValueError(f"Tool '{tool_name}' not found")
        
        server_name = getattr(tool, '_server_name', None)
        if not server_name:
            raise ValueError(f"Tool '{tool_name}' has no associated server")
        
        session = self.sessions.get(server_name)
        if not session:
            raise ValueError(f"Server '{server_name}' not connected")
        
        logger.info(f"🔧 Calling tool '{tool_name}' on server '{server_name}'")
        
        result = await session.call_tool(tool_name, arguments)
        return result
    
    def get_all_tools(self):
        """Return all available tools"""
        return self.tools
    
    async def cleanup(self):
        """Clean up all connections"""
        await self.exit_stack.aclose()

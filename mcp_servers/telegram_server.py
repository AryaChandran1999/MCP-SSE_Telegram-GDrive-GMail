from multiprocessing import Process, Manager, set_start_method
from telegram import Update, Bot
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from mcp.server.fastmcp import FastMCP  # or your correct MCP import
import os
import logging

# Always do this for Mac!
set_start_method("forkserver", force=True)

# Shared state will be passed as an argument and used in both processes
def run_bot(latest_message):
    from dotenv import load_dotenv
    load_dotenv()
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    print("Launching bot with token:", bot_token)
    if not bot_token or " " in bot_token:
        print("ERROR: Bot token is missing or invalid! Check your .env.")
        return

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        print("Handler triggered")
        if update.message and update.message.text:
            chat_id = update.message.chat_id
            text = update.message.text
            logger.info(f"📩 Received: '{text}' from chat {chat_id}")
            latest_message["text"] = text
            latest_message["chat_id"] = chat_id
            await update.message.reply_text("🤖 Processing your request...")

    application = Application.builder().token(bot_token).build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handler))
    application.run_polling()


def create_tools(mcp, latest_message):
    @mcp.tool()
    def get_telegram_message() -> dict:
        """
        Get the latest message received from Telegram.
        Also clears the shared message after reading.
        """
        text = latest_message.get("text")
        chat_id = latest_message.get("chat_id")
        print("MCP tool called: get_telegram_message", text, chat_id)
        # Clear after reading
        latest_message["text"] = None
        latest_message["chat_id"] = None
        if not text:
            return {"text": "", "chat_id": None, "status": "no_message"}
        return {"text": text, "chat_id": chat_id, "status": "success"}

    @mcp.tool()
    async def send_telegram_message(message: str, chat_id: int = None) -> dict:
        """
        Send a message back to Telegram.
        """
        from dotenv import load_dotenv
        load_dotenv()
        bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        logger = logging.getLogger(__name__)
        logger.info(f"📤 MCP tool called: send_telegram_message")
        target_chat_id = chat_id
        if not target_chat_id:
            return {"status": "error", "message": "No chat_id available"}
        try:
            bot = Bot(token=bot_token)
            await bot.send_message(chat_id=target_chat_id, text=message)
            logger.info(f"✅ Message sent to Telegram")
            return {"status": "success"}
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    manager = Manager()
    latest_message = manager.dict({"text": None, "chat_id": None})

    # Start the Telegram bot subprocess
    bot_proc = Process(target=run_bot, args=(latest_message,))
    bot_proc.start()

    # Set up and run the MCP server on this process
    mcp = FastMCP("telegram-mcp")
    create_tools(mcp, latest_message)
    import asyncio
    # After create_tools(...) and before mcp.run(...) add:

    async def print_tools():
        tools = await mcp.list_tools()
        print("Registered tool names:", [tool.name for tool in tools])

    asyncio.run(print_tools())
    mcp.settings.port = 8081  # Use 8081 or your preferred port

    logger.info("🚀 Starting Telegram MCP Server (SSE)...")
    mcp.run(transport="sse")

    # Optionally, you could join the bot_proc after mcp.run() to keep main process alive
    # bot_proc.join()

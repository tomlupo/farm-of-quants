"""Discord bot for farm-of-quants — per-channel routing to orchestrator phases."""

import asyncio
import logging
import os
import time

import discord
from dotenv import load_dotenv

load_dotenv()

from orchestrator import FarmOrchestrator
from fund.signal_adapter import signals_to_summary

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
logger = logging.getLogger("discord_bot")

BOT_TOKEN = os.environ["DISCORD_BOT_TOKEN"]
GUILD_ID = int(os.environ.get("DISCORD_GUILD_ID", "0"))
CATEGORY_NAME = os.environ.get("DISCORD_CATEGORY_NAME", "Farm")

CHANNEL_CONFIG = {
    "farm-signals": {
        "description": "Post tickers to analyze (e.g. 'NVDA AAPL MSFT')",
        "emoji": "📊",
    },
    "farm-trades": {
        "description": "Trade decisions and execution confirmations",
        "emoji": "💰",
    },
    "farm-content": {
        "description": "Request content (e.g. 'twitter thread for NVDA')",
        "emoji": "📝",
    },
    "farm-reports": {"description": "Auto-posted research reports", "emoji": "📄"},
    "farm-results": {
        "description": "Aggregated output from all pipelines",
        "emoji": "🏁",
    },
}

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

channel_map: dict[int, str] = {}  # channel_id -> channel_name
results_channel_id: int | None = None
active_messages: set[int] = set()


@client.event
async def on_ready():
    global results_channel_id
    logger.info("Logged in as %s", client.user)

    guild = (
        client.get_guild(GUILD_ID)
        if GUILD_ID
        else (client.guilds[0] if client.guilds else None)
    )
    if not guild:
        logger.warning("No guild found — channels disabled")
        return

    if not guild.me or not guild.me.guild_permissions.manage_channels:
        logger.warning("Missing manage_channels permission")
        return

    category = discord.utils.get(guild.categories, name=CATEGORY_NAME)
    if not category:
        category = await guild.create_category(CATEGORY_NAME)

    for ch_name, ch_config in CHANNEL_CONFIG.items():
        ch = discord.utils.get(category.text_channels, name=ch_name)
        if not ch:
            ch = await guild.create_text_channel(
                ch_name,
                category=category,
                topic=f"{ch_config['emoji']} {ch_config['description']}",
            )
            logger.info("Created #%s", ch_name)
        channel_map[ch.id] = ch_name
        if ch_name == "farm-results":
            results_channel_id = ch.id
        logger.info("Channel: #%s → %s", ch.name, ch_name)


@client.event
async def on_message(message: discord.Message):
    if message.author == client.user:
        return
    if message.id in active_messages:
        return

    text = message.content.strip()
    if len(text) < 3:
        return

    ch_name = channel_map.get(message.channel.id)
    if not ch_name:
        return

    active_messages.add(message.id)
    try:
        if ch_name == "farm-signals":
            await handle_signals(message, text)
        elif ch_name == "farm-content":
            await handle_content(message, text)
    finally:
        active_messages.discard(message.id)


async def handle_signals(message: discord.Message, text: str):
    """Run full analysis pipeline for posted tickers."""
    tickers = [
        t.strip().upper().lstrip("$")
        for t in text.replace(",", " ").split()
        if t.strip()
    ]
    if not tickers:
        await message.reply("Please provide ticker symbols (e.g. NVDA AAPL MSFT)")
        return

    status_msg = await message.reply(
        f"Analyzing {', '.join(tickers)}... (this may take a few minutes)"
    )

    loop = asyncio.get_running_loop()
    start_time = time.time()

    try:
        orch = FarmOrchestrator()
        result = await loop.run_in_executor(
            None,
            lambda: orch.run_full(tickers=tickers, trade_mode="simulate"),
        )
        duration = time.time() - start_time
        orch.close()

        summary = signals_to_summary(result["analyst_signals"])
        await status_msg.edit(content=f"Done! ({duration:.0f}s)")

        if len(summary) <= 1900:
            await message.reply(f"**Signals:**\n\n{summary}")
        else:
            await message.reply(summary[:1500] + "\n\n*(truncated)*")

    except Exception as e:
        duration = time.time() - start_time
        await status_msg.edit(content=f"**Error** ({duration:.0f}s): {e}")


async def handle_content(message: discord.Message, text: str):
    """Generate content from latest signals."""
    status_msg = await message.reply("Generating content...")

    loop = asyncio.get_running_loop()
    start_time = time.time()

    try:
        orch = FarmOrchestrator()
        # Parse tickers and content type from message
        words = text.upper().split()
        tickers = [
            w.lstrip("$") for w in words if w.lstrip("$").isalpha() and len(w) <= 6
        ]
        if not tickers:
            tickers = ["NVDA"]  # fallback

        content_type = "report"
        if "twitter" in text.lower() or "thread" in text.lower():
            content_type = "twitter"
        elif "linkedin" in text.lower():
            content_type = "linkedin"
        elif "newsletter" in text.lower():
            content_type = "newsletter"

        result = await loop.run_in_executor(
            None,
            lambda: orch.run_full(tickers=tickers, content_types=[content_type]),
        )
        duration = time.time() - start_time
        orch.close()

        content = result["content"].get(content_type, "No content generated")
        await status_msg.edit(content=f"Done! ({duration:.0f}s)")

        if len(content) <= 1900:
            await message.reply(f"**{content_type.title()}:**\n\n{content}")
        else:
            await message.reply(content[:1500] + "\n\n*(truncated)*")

    except Exception as e:
        duration = time.time() - start_time
        await status_msg.edit(content=f"**Error** ({duration:.0f}s): {e}")


def main():
    logger.info("Starting farm-of-quants Discord bot...")
    client.run(BOT_TOKEN, log_handler=None)


if __name__ == "__main__":
    main()

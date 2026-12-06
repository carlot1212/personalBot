"""Personal bot: a Discord bot of its own, separate from parkZoRa.

Run it with `python main.py`. Its Discord token is PERSONAL_BOT_DISCORD_API_KEY in `.env`, next to RIOT_API_KEY
and RIOT_REGION.
"""
import datetime
import logging
import os
from zoneinfo import ZoneInfo

import discord
from discord.ext import commands, tasks
from dotenv import load_dotenv

from record_tracker import send_daily_record

load_dotenv()

DAILY_RECORD_TIME = datetime.time(hour=5, tzinfo=ZoneInfo("America/Los_Angeles"))

# Posting to channels needs no privileged intents, so nothing has to be switched on in the developer portal.
bot = commands.Bot(command_prefix="!", intents=discord.Intents.default())


@bot.event
async def on_ready():
    print(f"Personal bot is ready, logged in as {bot.user.name}")

    # on_ready fires again after a reconnect: start each loop only once.
    if not daily_record.is_running():
        daily_record.start()


@tasks.loop(time=DAILY_RECORD_TIME)
async def daily_record():
    await send_daily_record(bot)


if __name__ == "__main__":
    token = os.getenv("PERSONAL_BOT_DISCORD_API_KEY")
    if not token:
        raise SystemExit("No Discord token for the personal bot. Add `PERSONAL_BOT_DISCORD_API_KEY=...` to `.env`.")

    handler = logging.FileHandler(filename="personal_bot.log", encoding="utf-8", mode="w")
    bot.run(token, log_handler=handler, log_level=logging.INFO)

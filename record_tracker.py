"""Record tracker: aoZoRa's League record for the last 24 hours, posted as W:L in #league."""
import datetime
import logging

import discord

from riot import RiotError, riot_session, get_account, get_matches, count_record

GAME_NAME = "aoZoRa"
TAG_LINE = "1212"
CHANNEL = "league"

# A child of the "discord" logger, so errors land in personal_bot.log with the bot's own logs.
log = logging.getLogger("discord.record_tracker")


async def last_24h_record():
    """(wins, losses) over the last 24 hours, not counting remakes."""
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=24)
    async with riot_session() as session:
        puuid = (await get_account(session, GAME_NAME, TAG_LINE))["puuid"]
        matches = await get_matches(session, puuid, count=100, start_time=since.timestamp())
    return count_record(matches, puuid)


async def send_daily_record(bot):
    try:
        await _send_daily_record(bot)
    except Exception:
        # Log and carry on: an uncaught error would stop the daily loop for good.
        log.exception("Daily record failed")


async def _send_daily_record(bot):
    try:
        wins, losses = await last_24h_record()
        message = f"{GAME_NAME}'s record for the last 24 hours: {wins}:{losses}"
    except RiotError as error:
        # Usually an expired dev key: say so in the channel rather than skip the day silently.
        message = f"Couldn't get {GAME_NAME}'s record for the last 24 hours: {error}"

    for guild in bot.guilds:
        channel = discord.utils.get(guild.text_channels, name=CHANNEL)
        if channel:
            await channel.send(message)

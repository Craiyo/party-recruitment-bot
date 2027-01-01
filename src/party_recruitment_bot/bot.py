import logging

import discord
from discord.ext import commands

logger = logging.getLogger(__name__)


class RecruitmentBot(commands.Bot):
    async def setup_hook(self) -> None:
        await self.load_extension("party_recruitment_bot.cogs.recruitment")
        synced = await self.tree.sync()
        logger.info("Synced %s application commands", len(synced))


def create_bot() -> RecruitmentBot:
    intents = discord.Intents.default()
    intents.message_content = True

    bot = RecruitmentBot(command_prefix="!", intents=intents)

    @bot.event
    async def on_ready() -> None:
        if bot.user:
            logger.info("Logged in as %s (ID: %s)", bot.user, bot.user.id)

    return bot

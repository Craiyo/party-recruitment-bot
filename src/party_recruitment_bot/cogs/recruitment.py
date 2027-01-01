from discord import app_commands
from discord.ext import commands


class RecruitmentCommands(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="party", description="Create a party recruitment post.")
    async def party(self, interaction):
        await interaction.response.send_message(
            "Recruitment creation is not implemented yet.",
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(RecruitmentCommands(bot))

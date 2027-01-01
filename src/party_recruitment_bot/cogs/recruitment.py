import logging

import discord
from discord import app_commands
from discord.ext import commands

from ..db.session import get_session_factory
from ..domain.role_parser import parse_role_definitions
from ..services.party import PartyService

logger = logging.getLogger(__name__)


class RecruitmentCommands(commands.Cog):
    party = app_commands.Group(name="party", description="Create and manage party recruitment.")

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @party.command(name="create", description="Create a party recruitment post and signup thread.")
    @app_commands.guild_only()
    @app_commands.describe(
        title="Recruitment post title (up to 256 characters).",
        description="Optional party description.",
        roles=(
            "One role per line. Use 'Role name | capacity'; use 'unlimited' for no cap. "
            "Example: Tank | 1, then a new line, Healer | 1."
        ),
        footer="Optional footer text.",
    )
    async def create_party(
        self,
        interaction: discord.Interaction,
        title: str,
        roles: str,
        description: str = "",
        footer: str = "",
    ) -> None:
        if interaction.guild_id is None or interaction.channel_id is None:
            await interaction.response.send_message(
                "Party recruitment can only be created inside a server channel.",
                ephemeral=True,
            )
            return

        if not title.strip() or len(title) > 256:
            await interaction.response.send_message(
                "The title must contain 1–256 characters.", ephemeral=True
            )
            return
        if len(description) > 4000 or len(footer) > 2000 or len(roles) > 4000:
            await interaction.response.send_message(
                "Description, footer, or role definitions exceed the allowed length.",
                ephemeral=True,
            )
            return

        try:
            role_definitions = parse_role_definitions(roles)
        except ValueError as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)
            return

        estimated_embed_length = (
            len(title)
            + len(description)
            + len(footer)
            + sum(len(role.name) + 32 for role in role_definitions)
        )
        if estimated_embed_length > 5700:
            await interaction.response.send_message(
                "The combined title, description, footer, and role text is too long "
                "for a Discord embed.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)

        try:
            session_factory = get_session_factory()
            async with session_factory() as session:
                party = await PartyService(session).create_party(
                    guild_id=interaction.guild_id,
                    creator_id=interaction.user.id,
                    channel_id=interaction.channel_id,
                    title=title,
                    description=description,
                    footer=footer,
                    roles=role_definitions,
                )
                party_id = party.id
                party_roles = list(party.roles)
        except Exception:
            logger.exception("Failed to persist a new party")
            await interaction.followup.send(
                "I couldn't save the party. Please try again or contact a server administrator.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title=title,
            description=description or None,
            colour=discord.Colour.blurple(),
        )
        embed.set_author(
            name=f"Organizer: {interaction.user.display_name}",
            icon_url=interaction.user.display_avatar.url,
        )
        embed.add_field(name="Party ID", value=f"`{str(party_id)[:8]}`", inline=True)
        embed.add_field(name="Status", value="Recruiting", inline=True)

        role_lines = [
            (
                f"**{role.position}. {role.name}** — 0/{role.capacity}"
                if role.capacity is not None
                else f"**{role.position}. {role.name}** — 0 (unlimited)"
            )
            for role in party_roles
        ]
        for start in range(0, len(role_lines), 8):
            chunk = role_lines[start : start + 8]
            end = start + len(chunk)
            embed.add_field(
                name=f"Roles {start + 1}–{end}",
                value="\n".join(chunk),
                inline=False,
            )
        if footer:
            embed.set_footer(text=footer)

        channel = interaction.channel
        if channel is None:
            await interaction.followup.send(
                "The party was saved, but I couldn't access the channel to publish it.",
                ephemeral=True,
            )
            return

        try:
            message = await channel.send(embed=embed)
        except discord.HTTPException:
            logger.exception(
                "Party %s was saved but its recruitment post could not be sent", party_id
            )
            await interaction.followup.send(
                "The party was saved, but Discord rejected the recruitment post. "
                "Please contact an administrator before creating it again.",
                ephemeral=True,
            )
            return

        thread_id = None
        try:
            thread = await message.create_thread(
                name=f"Party {str(party_id)[:8]} signups",
                auto_archive_duration=1440,
            )
            thread_id = thread.id
        except discord.HTTPException:
            logger.exception("Could not create signup thread for party %s", party_id)

        link_saved = False
        try:
            async with get_session_factory()() as session:
                await PartyService(session).attach_discord_message(
                    party_id=party_id,
                    message_id=message.id,
                    thread_id=thread_id,
                )
            link_saved = True
        except Exception:
            logger.exception("Could not save Discord message IDs for party %s", party_id)

        if not link_saved:
            await interaction.followup.send(
                f"Party post created: {message.jump_url}\n"
                "I couldn't save its Discord message linkage. Do not create a duplicate; "
                "an administrator needs to repair this party.",
                ephemeral=True,
            )
            return

        if thread_id is None:
            await interaction.followup.send(
                f"Party post created: {message.jump_url}\n"
                "However, I couldn't create its signup thread. An administrator "
                "will need to repair it.",
                ephemeral=True,
            )
            return

        await interaction.followup.send(
            f"Party created successfully: {message.jump_url}\n"
            f"Signup thread: <#{thread_id}>",
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(RecruitmentCommands(bot))

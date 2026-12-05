import discord
from discord import app_commands
from discord.ext import commands

ALLOWED_USER_ID = 1359512951693906053
COLOR_RED = discord.Color(0xDC2626)


class DMCog(commands.Cog):

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="dm", description="Send a direct message to a user via the bot.")
    @app_commands.describe(
        user="The user to send the direct message to",
        message="The message content to send",
        public="Whether the confirmation message should be visible publicly (default: False)",
    )
    async def dm_cmd(
        self,
        interaction: discord.Interaction,
        user: discord.User,
        message: str,
        public: bool = False,
    ):
        if interaction.user.id != ALLOWED_USER_ID:
            await interaction.response.send_message(
                "You do not have permission to use this command.",
                ephemeral=True,
            )
            return

        if user.bot:
            await interaction.response.send_message(
                "You cannot send direct messages to bots.",
                ephemeral=True,
            )
            return

        try:
            await user.send(message)
            confirm_embed = discord.Embed(
                description=f"Sent DM to {user.mention} (`{user.id}`):\n> {message}",
                color=COLOR_RED,
            )
            await interaction.response.send_message(
                embed=confirm_embed,
                ephemeral=not public,
            )
        except discord.Forbidden:
            await interaction.response.send_message(
                f"Could not DM {user.mention}. Their DMs are closed or they blocked the bot.",
                ephemeral=True,
            )
        except discord.HTTPException as e:
            await interaction.response.send_message(
                f"Failed to send DM: `{e}`",
                ephemeral=True,
            )


async def setup(bot: commands.Bot):
    await bot.add_cog(DMCog(bot))

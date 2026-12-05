import discord
from discord import app_commands
from discord.ext import commands

ALLOWED_USER_ID = 1359512951693906053
COLOR_RED = discord.Color(0xDC2626)


class DMModal(discord.ui.Modal, title="Send Direct Message"):
    message_content = discord.ui.TextInput(
        label="Message",
        style=discord.TextStyle.paragraph,
        placeholder="Type the message to send to the user...",
        required=True,
        max_length=2000,
    )

    def __init__(self, target: discord.User, public: bool):
        super().__init__()
        self.target = target
        self.public = public

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            description=self.message_content.value,
            color=COLOR_RED,
        )
        embed.set_footer(
            text=f"Sent from {interaction.guild.name}" if interaction.guild else "Direct Message",
            icon_url=interaction.guild.icon.url if (interaction.guild and interaction.guild.icon) else None,
        )

        try:
            await self.target.send(embed=embed)
            confirm_embed = discord.Embed(
                description=f"Successfully sent DM to {self.target.mention} (`{self.target.id}`).",
                color=COLOR_RED,
            )
            await interaction.response.send_message(
                embed=confirm_embed,
                ephemeral=not self.public,
            )
        except discord.Forbidden:
            await interaction.response.send_message(
                f"Could not DM {self.target.mention}. Their DMs are closed or they blocked the bot.",
                ephemeral=True,
            )
        except discord.HTTPException as e:
            await interaction.response.send_message(
                f"Failed to send DM: `{e}`",
                ephemeral=True,
            )


class DMCog(commands.Cog):

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="dm", description="Send a direct message to a user via the bot.")
    @app_commands.describe(
        user="The user to send the direct message to",
        public="Whether the confirmation message should be visible publicly (default: False)",
    )
    async def dm_cmd(
        self,
        interaction: discord.Interaction,
        user: discord.User,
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

        await interaction.response.send_modal(DMModal(target=user, public=public))


async def setup(bot: commands.Bot):
    await bot.add_cog(DMCog(bot))

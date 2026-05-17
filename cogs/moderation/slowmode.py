import discord
from discord.ext import commands

from utils import ui


class SlowModeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="slowmode", description="DÃ©finit le slowmode du salon.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def slowmode(self, ctx: discord.ApplicationContext, seconds: int = 5, channel: discord.TextChannel | None = None):
        if seconds < 0 or seconds > 21600:
            return await ui.respond(ctx, ui.warning("DurÃ©e invalide", "Choisis entre 0 et 21600 secondes."), ephemeral=True)
        channel = channel or ctx.channel
        await channel.edit(slowmode_delay=seconds, reason=f"Slowmode par {ctx.author}")
        await ui.respond(ctx, ui.success("Slowmode mis Ã  jour", f"{channel.mention}: `{ui.human_delta(seconds)}`."))


class SlowModeStateCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="slowmode_state", description="Affiche le slowmode actuel.")
    async def slowmode_state(self, ctx: discord.ApplicationContext, channel: discord.TextChannel | None = None):
        channel = channel or ctx.channel
        await ui.respond(ctx, ui.info("Ã‰tat slowmode", f"{channel.mention}: `{ui.human_delta(channel.slowmode_delay)}`."))


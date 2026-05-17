import discord
from discord.ext import commands

from utils import ui


class LockCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="lock", description="Verrouille un salon texte.")
    @commands.has_permissions(manage_channels=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def lock(self, ctx: discord.ApplicationContext, channel: discord.TextChannel | None = None, reason: str = "Aucune raison fournie"):
        channel = channel or ctx.channel
        overwrite = channel.overwrites_for(ctx.guild.default_role)
        overwrite.send_messages = False
        await channel.set_permissions(ctx.guild.default_role, overwrite=overwrite, reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("Salon verrouillÃ©", f"{channel.mention} est fermÃ© Ã  l'Ã©criture.\nRaison: {reason}"))


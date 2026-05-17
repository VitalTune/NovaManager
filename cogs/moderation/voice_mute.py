import discord
from discord.ext import commands

from utils import ui


class VoiceMuteCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="voice_mute", description="Mute un membre en vocal.")
    @commands.has_permissions(mute_members=True)
    @commands.bot_has_permissions(mute_members=True)
    async def voice_mute(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str = "Aucune raison fournie"):
        if not member.voice:
            return await ui.respond(ctx, ui.warning("Pas en vocal", "Ce membre n'est connectÃ© Ã  aucun salon vocal."), ephemeral=True)
        await member.edit(mute=True, reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("Micro coupÃ©", f"{member.mention} est mute en vocal."))


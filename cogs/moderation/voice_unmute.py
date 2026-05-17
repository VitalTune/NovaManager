import discord
from discord.ext import commands

from utils import ui


class VoiceUnmuteCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="voice_unmute", description="Unmute un membre en vocal.")
    @commands.has_permissions(mute_members=True)
    @commands.bot_has_permissions(mute_members=True)
    async def voice_unmute(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str = "Aucune raison fournie"):
        if not member.voice:
            return await ui.respond(ctx, ui.warning("Pas en vocal", "Ce membre n'est connectÃ© Ã  aucun salon vocal."), ephemeral=True)
        await member.edit(mute=False, reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("Micro rÃ©activÃ©", f"{member.mention} peut reparler en vocal."))


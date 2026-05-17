import discord
from discord.ext import commands

from utils import ui


class VocalKickCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="voice_kick", description="DÃ©connecte un membre du vocal.")
    @commands.has_permissions(move_members=True)
    @commands.bot_has_permissions(move_members=True)
    async def voice_kick(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str = "Aucune raison fournie"):
        if not member.voice:
            return await ui.respond(ctx, ui.warning("Pas en vocal", "Ce membre n'est connectÃ© Ã  aucun salon vocal."), ephemeral=True)
        await member.move_to(None, reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("Membre dÃ©connectÃ©", f"{member.mention} a Ã©tÃ© retirÃ© du vocal."))


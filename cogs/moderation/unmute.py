import discord
from discord.ext import commands

from utils import ui


class UnmuteCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="unmute", description="Retire le timeout d'un membre.")
    @commands.has_permissions(moderate_members=True)
    @commands.bot_has_permissions(moderate_members=True)
    async def unmute(self, ctx: discord.ApplicationContext, member: discord.Member, reason: str = "Aucune raison fournie"):
        await member.remove_timeout(reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("Timeout retirÃ©", f"{member.mention} peut reparler.\nRaison: {reason}"))


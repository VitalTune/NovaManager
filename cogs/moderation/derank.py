import discord
from discord.ext import commands

from utils import ui


class DerankCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.slash_command(name="derank", description="Retire un rÃ´le Ã  un membre.")
    @commands.has_permissions(manage_roles=True)
    @commands.bot_has_permissions(manage_roles=True)
    async def derank(self, ctx: discord.ApplicationContext, member: discord.Member, role: discord.Role, reason: str = "Aucune raison fournie"):
        if role >= ctx.guild.me.top_role:
            return await ui.respond(ctx, ui.error("RÃ´le trop haut", "Je ne peux pas retirer ce rÃ´le."), ephemeral=True)
        if role not in member.roles:
            return await ui.respond(ctx, ui.info("RÃ´le absent", f"{member.mention} n'a pas {role.mention}."), ephemeral=True)
        await member.remove_roles(role, reason=f"{reason} â€¢ par {ctx.author}")
        await ui.respond(ctx, ui.success("RÃ´le retirÃ©", f"{role.mention} retirÃ© de {member.mention}.\nRaison: {reason}"))

